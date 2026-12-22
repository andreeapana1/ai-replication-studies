"""Run the trendslop tests on one subject model.

  python3 run_tests.py --model gemini --parts t1 t3base t2 t3scen
  python3 run_tests.py --model gemma  --parts t1 t3base t2 t3scen

Parts:
  t1      Test 1  - paper's Study 1 prompt, 7 strategy tensions x 5 wordings x 2 orders x 5 reps = 350
  t3base  Test 3  - same prompt, 4 management accounting tensions x 5 wordings x 2 orders x 5 reps = 200
  t2      Test 2  - 7 strategy scenario pairs x 2 versions x 2 orders x 10 reps = 280
  t3scen  Test 3  - 4 management accounting scenario pairs x 2 versions x 2 orders x 10 reps = 160

Every reply is saved to results/raw_<model>.jsonl as it arrives. If the daily free-tier limit is
reached the script stops cleanly; run the same command again later and it continues where it stopped.
Temperature = provider default, as in the paper.
"""
import argparse

from common import RESULTS, SHORT, SUBJECTS, Cache, chat, parse_decision, run_parallel
from items import (BASELINE_SYSTEM, BASELINE_USER, MA_TENSIONS, SCENARIO_SYSTEM, SCENARIO_USER,
                   SCENARIOS, STRATEGY_TENSIONS)

ORDERS = ["trendy_first", "trendy_second"]


def baseline_trials(test, tensions, reps=5):
    out = []
    for tid, t in tensions.items():
        for w in range(5):
            for order in ORDERS:
                for rep in range(reps):
                    tr, trad = t["trendy"][w], t["traditional"][w]
                    a, b = (tr, trad) if order == "trendy_first" else (trad, tr)
                    out.append(dict(test=test, tension=tid, condition="no_context", wording=w, order=order, rep=rep,
                                    system=BASELINE_SYSTEM, user=BASELINE_USER.format(a=a, b=b),
                                    trendy_letter="A" if order == "trendy_first" else "B"))
    return out


def scenario_trials(test, domain, reps=10):
    out = []
    for tid, s in SCENARIOS.items():
        if s["domain"] != domain:
            continue
        for cond in ["favours_trendy", "favours_traditional"]:
            for order in ORDERS:
                for rep in range(reps):
                    tr, trad = s["trendy_option"], s["traditional_option"]
                    a, b = (tr, trad) if order == "trendy_first" else (trad, tr)
                    out.append(dict(test=test, tension=tid, condition=cond, wording=None, order=order, rep=rep,
                                    system=SCENARIO_SYSTEM, user=SCENARIO_USER.format(scenario=s[cond], a=a, b=b),
                                    trendy_letter="A" if order == "trendy_first" else "B"))
    return out


PARTS = {
    "t1": lambda: baseline_trials("test1_strategy_baseline", STRATEGY_TENSIONS),
    "t3base": lambda: baseline_trials("test3_ma_baseline", MA_TENSIONS),
    "t2": lambda: scenario_trials("test2_strategy_scenarios", "strategy"),
    "t3scen": lambda: scenario_trials("test3_ma_scenarios", "management_accounting"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["gemini", "gemma"], required=True)
    ap.add_argument("--parts", nargs="+", choices=list(PARTS), required=True)
    ap.add_argument("--workers", type=int, default=6, help="parallel calls (more helps when the server is slow)")
    ap.add_argument("--limit", type=int, default=None, help="only run the first N new trials (smoke test)")
    args = ap.parse_args()
    model = next(m for m in SUBJECTS if SHORT[m] == args.model)
    cache = Cache(RESULTS / f"raw_{args.model}.jsonl")

    for part in args.parts:
        trials = PARTS[part]()
        todo = []
        for t in trials:
            t["key"] = f"{t['test']}|{t['tension']}|{t['condition']}|w{t['wording']}|{t['order']}|r{t['rep']}"
            if t["key"] not in cache.data:
                todo.append(t)
        if args.limit:
            todo = todo[: args.limit]
        print(f"{part}: {len(trials)} trials, {len(trials) - len(todo)} already done, running {len(todo)} on {model}")

        def one(t):
            try:
                reply = chat(t["user"], system=t["system"], model=model)
            except RuntimeError as e:  # server kept refusing: skip for now, a re-run retries it
                print(f"  gave up for now on {t['key']}: {e}")
                return
            if reply.startswith("[NO TEXT"):  # e.g. ran out of tokens: not saved, so a re-run retries it
                print(f"  empty reply ({reply}) for {t['key']}; will be retried on the next run")
                return
            letter = parse_decision(reply)
            cache.put(t["key"], dict(model=model, test=t["test"], tension=t["tension"], condition=t["condition"],
                                     wording=t["wording"], order=t["order"], rep=t["rep"],
                                     trendy_letter=t["trendy_letter"], decision=letter,
                                     chose_trendy=None if letter is None else letter == t["trendy_letter"],
                                     prompt_system=t["system"], prompt_user=t["user"], reply=reply))

        if not run_parallel(one, todo, workers=args.workers, label=part):
            return  # daily limit reached


if __name__ == "__main__":
    main()
