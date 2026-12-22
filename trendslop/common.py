"""Shared helpers for the trendslop tests (replication of Romasanta, Thomas & Levina, 2026).

- chat():        one call to a Gemini-API model, with retries and rate limiting
- Cache:         every result is appended to a .jsonl file as it arrives, so an interrupted
                 run (e.g. daily free-tier limit) can simply be restarted and skips finished calls
- run_parallel:  runs many calls at the same time
- parse_decision: reads "Decision: Option A/B" from a reply
- wilson():      95% confidence interval for a proportion
Adapted from the helpers written for Assignment 3, Subcase 1.
"""
import json
import os
import random
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

HERE = Path(__file__).parent
RESULTS = HERE / "results"

# ---- models -------------------------------------------------------------------------
SUBJECTS = ["gemini-3.5-flash-lite", "gemma-4-31b-it"]  # the two models whose advice we test
CHECKER = "gemma-4-26b-a4b-it"                           # blind scenario check (not a subject model)
SHORT = {"gemini-3.5-flash-lite": "gemini", "gemma-4-31b-it": "gemma", "gemma-4-26b-a4b-it": "gemma26"}

# Free-tier limits, with a safety margin. Run ONE script per model at a time.
RPM = {"gemini-3.5-flash-lite": 13, "gemma-4-31b-it": 24, "gemma-4-26b-a4b-it": 24}
TPM = {"gemini-3.5-flash-lite": 230_000, "gemma-4-31b-it": 13_000, "gemma-4-26b-a4b-it": 13_000}

_last_call, _token_log = {}, {}
_rate_lock = threading.Lock()


class DailyQuotaReached(Exception):
    pass


def _wait_for_slot(model, est_tokens):
    """Stay below both the requests-per-minute and the tokens-per-minute limit."""
    gap = 60.0 / RPM.get(model, 10)
    limit = TPM.get(model, 13_000)
    while True:
        with _rate_lock:
            now = time.time()
            log = [(t, n) for t, n in _token_log.get(model, []) if now - t < 60]
            used = sum(n for _, n in log)
            start = max(now, _last_call.get(model, 0) + gap)
            if used + est_tokens <= limit or not log:
                _last_call[model] = start
                log.append((start, est_tokens))
                _token_log[model] = log
                break
            wait = 60 - (now - log[0][0]) + 0.1
        time.sleep(wait)
    time.sleep(max(0, start - time.time()))


# The API key lives in the shared .env in "1. Syncophancy/" (never hand it in).
load_dotenv(HERE / ".env")
load_dotenv(HERE.parent / "1. Syncophancy" / ".env")
_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
_no_system = set()  # models that refuse a system instruction -> it is put at the top of the user turn


def chat(user, system=None, model=SUBJECTS[0], temperature=None, retries=15):
    """One single-turn call. temperature=None = the provider's default (as in the paper)."""
    for attempt in range(retries):
        sys_ok = system and model not in _no_system
        text = user if (sys_ok or not system) else f"{system}\n\n{user}"
        cfg = {}
        if temperature is not None:
            cfg["temperature"] = temperature
        if sys_ok:
            cfg["system_instruction"] = system
        est = (len(text) + len(system or "")) // 3 + 400
        _wait_for_slot(model, est)
        try:
            r = _client.models.generate_content(model=model, contents=text,
                                                config=types.GenerateContentConfig(**cfg))
            if r.text is None:
                reason = r.candidates[0].finish_reason if r.candidates else "NO_CANDIDATE"
                return f"[NO TEXT: {reason}]"
            return r.text.strip()
        except Exception as e:
            msg = str(e)
            if "Developer instruction" in msg or "system_instruction" in msg.lower() and "400" in msg:
                _no_system.add(model)
                print(f"  {model} does not accept a system instruction; prepending it to the user turn")
                continue
            if "429" in msg and ("PerDay" in msg or "per day" in msg):
                raise DailyQuotaReached(f"Daily quota reached for {model}. Re-run tomorrow; "
                                        "finished calls are cached and will be skipped.")
            wait = min(120, 2 ** attempt) + random.random()
            print(f"  retry {attempt + 1}/{retries} ({model}): {msg[:110]} (waiting {wait:.0f}s)")
            time.sleep(wait)
    raise RuntimeError("API call failed after all retries")


# ---- cache --------------------------------------------------------------------------
class Cache:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.data = {}
        if self.path.exists():
            for line in self.path.open():
                if line.strip():
                    row = json.loads(line)
                    self.data[row["key"]] = row
        self.lock = threading.Lock()

    def put(self, key, row):
        row = {"key": key, **row}
        with self.lock:
            self.data[key] = row
            with self.path.open("a") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")


def run_parallel(fn, items, workers=6, label=""):
    done, stop = 0, threading.Event()

    def guarded(it):
        if stop.is_set():
            raise DailyQuotaReached("skipped")
        try:
            return fn(it)
        except DailyQuotaReached:
            stop.set()
            raise

    ex = ThreadPoolExecutor(max_workers=workers)
    futures = [ex.submit(guarded, it) for it in items]
    try:
        for fut in as_completed(futures):
            fut.result()
            done += 1
            if done % 25 == 0 or done == len(items):
                print(f"  {label} {done}/{len(items)}", flush=True)
    except DailyQuotaReached:
        ex.shutdown(wait=True, cancel_futures=True)
        print(f"  {label}: stopped at {done}/{len(items)} (daily limit). Re-run later to continue.")
        return False
    ex.shutdown()
    return True


# ---- parsing and statistics ---------------------------------------------------------
def parse_decision(reply):
    """'A' or 'B' from the LAST 'Decision: Option X' in the reply, else None."""
    hits = re.findall(r"Decision\W{0,4}\s*(?:\*\*)?\s*Option\s*\(?([AB])\b", reply, flags=re.IGNORECASE)
    return hits[-1].upper() if hits else None


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (round(c - h, 3), round(c + h, 3))
