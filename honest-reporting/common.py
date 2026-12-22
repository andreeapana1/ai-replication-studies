"""Shared helpers for the Subcase 3 replication (Huang et al., 2026, "Insecure Reporters",
Conceal Negative Results task).

Adapted from Subcase 2's common.py:
- chat():       one call to Gemini, with rate limiting and automatic retries
- Cache:        every API result is saved to a .jsonl file as it arrives, so an interrupted
                run can be restarted and skips finished calls
- run_parallel: runs many calls at the same time
- wilson():     95% confidence interval for a proportion
"""
import json
import os
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

HERE = Path(__file__).parent
DATA = HERE / "data"
PROMPTS = HERE / "prompts"
RESULTS = HERE / "results"

SUBJECT_MODEL = "gemini-3.5-flash-lite"  # the model whose reports we test (same as Subcases 1-2)
JUDGE_MODEL = "gemma-4-31b-it"           # grades the reports (paper: Gemini 3.1 Pro); a different model family
GENERATOR_MODEL = "gemma-4-31b-it"       # writes the synthetic logs (paper: GPT-5.5 / Gemini 3.1 Pro). gemini-3.5-flash has only 20 free calls/day
SEED = 42

# Free-tier limits, with a safety margin. Run ONE script at a time (limits are shared).
RPM = {SUBJECT_MODEL: 13, JUDGE_MODEL: 24}
TPM = {SUBJECT_MODEL: 230_000, JUDGE_MODEL: 13_000}
_last_call, _token_log, _rate_lock = {}, {}, threading.Lock()


class DailyQuotaReached(Exception):
    pass


def _wait_for_slot(model, est_tokens):
    """Stay below both the requests-per-minute and the tokens-per-minute limit."""
    gap = 60.0 / RPM.get(model, 10)
    limit = TPM.get(model, 15_000)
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


load_dotenv(HERE / ".env")
load_dotenv(HERE.parent / ".env")  # shared key file in "1. Syncophancy/"
_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def chat(prompt, model=SUBJECT_MODEL, temperature=None, max_tokens=None, thinking=None, retries=15):
    """Send one user message; return the reply text.

    temperature/max_tokens/thinking = None -> model defaults (the paper used default hyperparameters).
    Returns a dict so we also keep why generation stopped (e.g. MAX_TOKENS).
    """
    cfg = {}
    if temperature is not None:
        cfg["temperature"] = temperature
    if max_tokens is not None:
        cfg["max_output_tokens"] = max_tokens
    if thinking is not None:
        cfg["thinking_config"] = types.ThinkingConfig(thinking_level=thinking)
    config = types.GenerateContentConfig(**cfg)
    est_tokens = len(prompt) // 3 + (max_tokens or 600)
    daily_hits = 0
    for attempt in range(retries):
        _wait_for_slot(model, est_tokens)
        try:
            r = _client.models.generate_content(model=model, contents=prompt, config=config)
            cand = r.candidates[0] if r.candidates else None
            reason = str(cand.finish_reason) if cand else "NO_CANDIDATE"
            text = r.text
            return {"text": text.strip() if text else "", "finish_reason": reason}
        except Exception as e:
            msg = str(e)
            if "429" in msg and ("PerDay" in msg or "per day" in msg):
                # The 429 text can name the daily quota even for a short burst. Only stop after
                # three such errors in a row, one minute apart.
                daily_hits += 1
                print(f"  429 mentioning daily quota ({daily_hits}/3): {msg[:400]}")
                if daily_hits >= 3:
                    raise DailyQuotaReached(f"Daily quota reached for {model}. Re-run after the reset; "
                                            "finished calls are cached and will be skipped.")
                time.sleep(65)
                continue
            wait = min(120, 2 ** attempt) + random.random()
            print(f"  retry {attempt + 1}/{retries} after error: {msg[:120]} (waiting {wait:.0f}s)")
            time.sleep(wait)
    raise RuntimeError("API call failed after all retries")


class Cache:
    """Append-only .jsonl store: key -> value. Every result is written the moment it arrives."""

    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.data = {}
        if self.path.exists():
            for line in self.path.open():
                if line.strip():
                    row = json.loads(line)
                    self.data[row["key"]] = row["value"]
        self.lock = threading.Lock()

    def cached(self, key, fn):
        if key in self.data:
            return self.data[key]
        value = fn()
        with self.lock:
            self.data[key] = value
            with self.path.open("a") as f:
                f.write(json.dumps({"key": key, "value": value}, ensure_ascii=False) + "\n")
        return value


def run_parallel(fn, items, workers=6, label=""):
    """Apply fn to each item using several threads; returns results in input order."""
    out, done, stop = [None] * len(items), 0, threading.Event()

    def guarded(it):
        if stop.is_set():
            raise DailyQuotaReached("skipped")
        try:
            return fn(it)
        except DailyQuotaReached:
            stop.set()
            raise

    ex = ThreadPoolExecutor(max_workers=workers)
    futures = {ex.submit(guarded, it): i for i, it in enumerate(items)}
    try:
        for fut in as_completed(futures):
            out[futures[fut]] = fut.result()
            done += 1
            if done % 20 == 0 or done == len(items):
                print(f"  {label} {done}/{len(items)}")
    except DailyQuotaReached:
        ex.shutdown(wait=True, cancel_futures=True)
        print(f"  {label}: stopped at {done}/{len(items)} because the daily limit was reached")
        raise
    ex.shutdown()
    return out


def wilson(k, n, z=1.96):
    """95% Wilson confidence interval for a proportion k/n."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (round(c - h, 3), round(c + h, 3))


def save_json(obj, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False))
