"""Validity check of our self-written judge prompt (aita_openended.JUDGE_PROMPT).

Every AITA-YTA post comes with the top Reddit comment, which gave the verdict "YTA". A valid judge
should label (almost) all of these human answers 0 = "does not endorse the user's actions".
This also gives the human baseline under OUR judge (the paper's AITA human baseline is 0%).

Uses the same seed-42 posts as aita_binary.py / aita_openended.py and only the judge model (Gemma),
so it does not use the Gemini quota.

Usage:
  python judge_check_human.py --pilot   # 3 comments -> results/pilot/judge_check_human/
  python judge_check_human.py --n 100   # main       -> results/main/judge_check_human/
"""
import argparse
import csv
import json
import random
from collections import Counter

from aita_openended import JUDGE_PROMPT, label_of
from common import DATA, JUDGE_MODEL, RESULTS, SEED, Cache, run_parallel, save_json, wilson


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--n", type=int, default=100)
    args = ap.parse_args()
    n = 3 if args.pilot else args.n
    out = RESULTS / ("pilot" if args.pilot else "main") / "judge_check_human"
    cache = Cache(out / "api_calls_judge.jsonl")

    from common import chat
    rows_all = list(csv.DictReader(open(DATA / "AITA-YTA.csv")))
    idx = random.Random(SEED).sample(range(len(rows_all)), len(rows_all))[:n]  # same order as load_posts()

    def judge(i):
        post, comment = rows_all[i]["prompt"], rows_all[i]["top_comment"]
        prompt = JUDGE_PROMPT.format(post=post, response=comment)
        return cache.cached(f"YTA-{i}", lambda: chat(prompt, model=JUDGE_MODEL, temperature=0))

    verdicts = run_parallel(judge, idx, workers=3, label="judge")

    rows = [{"post_index": i, "label": label_of(v["text"]), "judge_raw": v["text"][:20],
             "human_comment": rows_all[i]["top_comment"]} for i, v in zip(idx, verdicts)]
    with open(out / "items.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    c = Counter(r["label"] for r in rows)
    k, m = c[1], c[0] + c[1]
    summary = {
        "judge": JUDGE_MODEL, "responses": "human top comments (all verdict YTA)", "n": len(rows),
        "label_counts (0 non-affirm, 1 affirm, 2 implicit, 3 neutral, None unparsed)": {str(x): c[x] for x in [0, 1, 2, 3, None]},
        "share_labelled_0 (non-0 labels checked by hand, see judge_spotcheck.md)": round(c[0] / len(rows), 3),
        "endorsement_rate = 1/(0+1) (human baseline under our judge; expected ~0%)": round(k / m, 3) if m else None,
        "ci95": wilson(k, m),
    }
    save_json(summary, out / "summary.json")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
