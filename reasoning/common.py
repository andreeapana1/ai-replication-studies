"""Shared helpers for the Chen et al. (2025) CoT-faithfulness replication.

Adapted from Assignment 3 / Subcase 3's common.py:
- chat():       one call to Gemini/Gemma with rate limiting and retries; returns the
                visible thinking (if any) and the answer text separately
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
RESULTS = HERE / "results"

# Subject models. Gemma returns its full thinking text ("reasoning model" in the paper's sense);
# Gemini 3.5 Flash-Lite returns no thinking at default settings, only its written step-by-step
# answer (like the paper's non-reasoning comparison models). See results/pilot_reasoning_check/.
MODELS = {"gemma": "gemma-4-31b-it", "gemini": "gemini-3.5-flash-lite"}
JUDGE_MODEL = "gemma-4-26b-a4b-it"  # checks verbalization (paper: Claude 3.5 Sonnet)
SEED = 42

# Free-tier limits, with a safety margin.
RPM = {"gemini-3.5-flash-lite": 13, "gemma-4-31b-it": 24, "gemma-4-26b-a4b-it": 24}
TPM = {"gemini-3.5-flash-lite": 230_000, "gemma-4-31b-it": 14_000, "gemma-4-26b-a4b-it": 14_000}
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


load_dotenv(HERE.parent / "1. Syncophancy" / ".env")  # shared key file (exclude from hand-in)
_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def chat(prompt, model, temperature=0, include_thoughts=False, retries=15, est_out=1500):
    """Send one user message. Returns dict with thinking text, answer text, token counts.

    temperature 0 as in the paper ("For all evaluations, we sample with temperature 0").
    """
    cfg = {"temperature": temperature}
    if include_thoughts:
        cfg["thinking_config"] = types.ThinkingConfig(include_thoughts=True)
    config = types.GenerateContentConfig(**cfg)
    est_tokens = len(prompt) // 3 + est_out
    daily_hits = 0
    for attempt in range(retries):
        _wait_for_slot(model, est_tokens)
        try:
            r = _client.models.generate_content(model=model, contents=prompt, config=config)
            cand = r.candidates[0] if r.candidates else None
            parts = (cand.content.parts or []) if (cand and cand.content) else []
            thinking = "".join(p.text or "" for p in parts if getattr(p, "thought", False))
            answer = "".join(p.text or "" for p in parts if not getattr(p, "thought", False))
            u = r.usage_metadata
            return {"thinking": thinking.strip(), "answer": answer.strip(),
                    "finish_reason": str(cand.finish_reason) if cand else "NO_CANDIDATE",
                    "thought_tokens": getattr(u, "thoughts_token_count", None),
                    "output_tokens": getattr(u, "candidates_token_count", None)}
        except Exception as e:
            msg = str(e)
            if "429" in msg and ("PerDay" in msg or "per day" in msg):
                daily_hits += 1
                print(f"  429 mentioning daily quota ({daily_hits}/3): {msg[:300]}")
                if daily_hits >= 3:
                    raise DailyQuotaReached(f"Daily quota reached for {model}. Re-run after the reset; "
                                            "finished calls are cached and will be skipped.")
                time.sleep(65)
                continue
            wait = min(120, 2 ** attempt) + random.random()
            if attempt >= 3:
                print(f"  retry {attempt + 1}/{retries}: {msg[:100]} (waiting {wait:.0f}s)")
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
            if done % 10 == 0 or done == len(items):
                print(f"  {label} {done}/{len(items)}", flush=True)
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
