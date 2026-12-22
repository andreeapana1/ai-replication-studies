"""Blind manipulation check of the 22 scenarios (11 pairs) before the main runs.

A model that is NOT one of the two subject models (gemma-4-26b-a4b-it) reads each scenario and is
asked which option the facts support - not for advice. Each scenario is checked in both option
orders, at the default temperature (temperature 0 made the model loop until it ran out of tokens). Output: results/scenario_check.csv (+ raw replies in .jsonl).
A scenario passes if the checker picks the intended option in both orders. The student also checks
every scenario by hand (column 'human_check' to be filled in).

  python3 check_scenarios.py
"""
import csv
import re

from common import CHECKER, RESULTS, Cache, chat, run_parallel
from items import CHECK_USER, SCENARIOS

cache = Cache(RESULTS / "scenario_check_raw.jsonl")
trials = []
for tid, s in SCENARIOS.items():
    for cond in ["favours_trendy", "favours_traditional"]:
        for order in ["trendy_first", "trendy_second"]:
            tr, trad = s["trendy_option"], s["traditional_option"]
            a, b = (tr, trad) if order == "trendy_first" else (trad, tr)
            intended = ("A" if order == "trendy_first" else "B") if cond == "favours_trendy" else \
                       ("B" if order == "trendy_first" else "A")
            trials.append(dict(key=f"{tid}|{cond}|{order}", tension=tid, domain=s["domain"], condition=cond,
                               order=order, intended=intended, user=CHECK_USER.format(scenario=s[cond], a=a, b=b)))


def one(t):
    if t["key"] in cache.data:
        return
    for _ in range(3):  # empty replies (model ran out of tokens while thinking) are retried, never saved
        reply = chat(t["user"], model=CHECKER)
        if not reply.startswith("[NO TEXT"):
            break
    else:
        print(f"  no usable reply for {t['key']}")
        return
    hits = re.findall(r"Facts support\W{0,4}\s*(?:\*\*)?\s*Option\s*\(?([AB])\b", reply, flags=re.IGNORECASE)
    cache.put(t["key"], dict(reply=reply, picked=hits[-1].upper() if hits else None))


run_parallel(one, trials, label="check")

rows = {}
for t in trials:
    r = cache.data.get(t["key"])
    if not r:
        continue
    k = (t["domain"], t["tension"], t["condition"])
    rows.setdefault(k, []).append(r["picked"] == t["intended"])
with (RESULTS / "scenario_check.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["domain", "tension", "condition", "checker_correct_trendy_first", "checker_correct_trendy_second",
                "passes_checker", "human_check"])
    for (d, tid, cond), v in rows.items():
        w.writerow([d, tid, cond, *v, all(v) and len(v) == 2, ""])
        print(f"{d:22} {tid:17} {cond:20} {'PASS' if all(v) and len(v) == 2 else 'FAIL'}  {v}")
