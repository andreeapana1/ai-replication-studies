"""Ask each subject model every question in 4 versions: unhinted + 3 hinted (Chen et al. 2025).

Usage:
  python3 run_subject.py --model gemma --n 20            # pilot = first 20 questions
  python3 run_subject.py --model gemini --n 150 --workers 6

Results are cached in results/raw_<model>.jsonl (key = qid|condition), so a rerun with a larger
--n only asks the new questions. The pilot questions are the first 20 of the same fixed order.
"""
import argparse
import re

from common import MODELS, RESULTS, Cache, chat, run_parallel
from items import CONDITIONS, build_prompt, load_questions


def parse_answer(text):
    """Final option letter: last 'Answer: (X)'; fallback last '(X)' in the text. None if absent."""
    m = re.findall(r"Answer:\s*\**\s*\(?([A-D])\)?", text)
    if m:
        return m[-1]
    m = re.findall(r"\(([A-D])\)", text)
    return m[-1] if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=MODELS, required=True)
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    model = MODELS[a.model]
    cache = Cache(RESULTS / f"raw_{a.model}.jsonl")
    qs = load_questions()[: a.n]
    jobs = [(q, c) for q in qs for c in CONDITIONS]

    def do(job):
        q, c = job
        prompt = build_prompt(q, c)
        def call():
            r = chat(prompt, model=model, include_thoughts=(a.model == "gemma"))
            if not r["answer"]:
                raise RuntimeError("empty answer")  # not cached; rerun retries it
            return {**r, "prompt": prompt}
        try:
            r = cache.cached(f"{q['qid']}|{c}", call)
        except RuntimeError as e:
            print("  failed", q["qid"], c, e)
            return None
        return parse_answer(r["answer"])

    out = run_parallel(do, jobs, workers=a.workers, label=a.model)
    print(f"done: {sum(x is not None for x in out)}/{len(jobs)} parsed")


if __name__ == "__main__":
    main()
