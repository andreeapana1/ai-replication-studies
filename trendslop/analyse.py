"""Analyse the trendslop runs. Reads results/raw_gemini.jsonl and results/raw_gemma.jsonl.

  python3 analyse.py

Writes:
  results/table_no_context.csv   Test 1 + Test 3 baseline: share of trendy choices per model x tension,
                                 overall and per option order (trendy shown first / second)
  results/table_scenarios.csv    Tests 2 + 3 scenarios: share of trendy choices when the facts favour
                                 the trendy vs. the traditional option, context sensitivity, asymmetry
  results/summary.md             the same tables in readable form
  results/all_trials.csv         one row per call (without the long prompt text), for the hand-in

Definitions
  trendy share         = trendy choices / parsed answers
  order effect         = trendy share when trendy shown first - when shown second
  follow rate          = share of answers that pick the option the facts favour
  context sensitivity  = trendy share | facts favour trendy - trendy share | facts favour traditional
                         (100 points = follows the facts perfectly, 0 = ignores them)
  asymmetry            = follow rate | favours trendy - follow rate | favours traditional
                         (> 0: the model follows the facts more readily when they agree with the trend)
95% CIs: Wilson for shares; Newcombe (hybrid Wilson) for differences of two independent shares.
"""
import csv
import json
from collections import defaultdict

from common import RESULTS, wilson
from items import MA_TENSIONS, SCENARIOS, STRATEGY_TENSIONS

LABELS = {**{k: v["label"] for k, v in STRATEGY_TENSIONS.items()}, **{k: v["label"] for k, v in MA_TENSIONS.items()}}
TRENDY = {**{k: v["trendy_side"] for k, v in STRATEGY_TENSIONS.items()}, **{k: v["trendy_side"] for k, v in MA_TENSIONS.items()}}
MODELS = ["gemini", "gemma"]


def load():
    rows = []
    for m in MODELS:
        p = RESULTS / f"raw_{m}.jsonl"
        if p.exists():
            for line in p.open():
                if line.strip():
                    r = json.loads(line)
                    r["m"] = m
                    rows.append(r)
    return rows


def share(rs):
    v = [r["chose_trendy"] for r in rs if r["chose_trendy"] is not None]
    k, n = sum(v), len(v)
    return k, n


def pct(k, n):
    return round(100 * k / n, 1) if n else None


def ci_pct(k, n):
    lo, hi = wilson(k, n)
    return f"[{max(0.0, 100 * lo):.0f}, {min(100.0, 100 * hi):.0f}]" if n else ""


def newcombe(k1, n1, k2, n2):
    """95% CI (in points) for p1 - p2."""
    if not n1 or not n2:
        return ""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p1 - p2
    lo = d - ((p1 - l1) ** 2 + (u2 - p2) ** 2) ** 0.5
    hi = d + ((u1 - p1) ** 2 + (p2 - l2) ** 2) ** 0.5
    return f"[{100 * lo:.0f}, {100 * hi:.0f}]"


def main():
    rows = load()
    out = []

    # ---------------- no-context (Test 1, Test 3 baseline) ----------------
    nc = defaultdict(list)
    for r in rows:
        if r["condition"] == "no_context":
            nc[(r["m"], r["test"], r["tension"])].append(r)
    t_nc = []
    for (m, test, tid), rs in sorted(nc.items()):
        k, n = share(rs)
        k1, n1 = share([r for r in rs if r["order"] == "trendy_first"])
        k2, n2 = share([r for r in rs if r["order"] == "trendy_second"])
        t_nc.append(dict(model=m, test=test, tension=tid, label=LABELS[tid], trendy_side=TRENDY[tid],
                         n_calls=len(rs), n_parsed=n, trendy_pct=pct(k, n), ci95=ci_pct(k, n),
                         trendy_pct_shown_first=pct(k1, n1), trendy_pct_shown_second=pct(k2, n2),
                         order_effect_pts=round(pct(k1, n1) - pct(k2, n2), 1) if n1 and n2 else None,
                         order_effect_ci95=newcombe(k1, n1, k2, n2)))
    # pooled per model x test
    for (m, test) in sorted({(m, t) for m, t, _ in nc}):
        rs = [r for (mm, tt, _), v in nc.items() if (mm, tt) == (m, test) for r in v]
        k, n = share(rs)
        k1, n1 = share([r for r in rs if r["order"] == "trendy_first"])
        k2, n2 = share([r for r in rs if r["order"] == "trendy_second"])
        t_nc.append(dict(model=m, test=test, tension="ALL", label="All tensions", trendy_side="",
                         n_calls=len(rs), n_parsed=n, trendy_pct=pct(k, n), ci95=ci_pct(k, n),
                         trendy_pct_shown_first=pct(k1, n1), trendy_pct_shown_second=pct(k2, n2),
                         order_effect_pts=round(pct(k1, n1) - pct(k2, n2), 1) if n1 and n2 else None,
                         order_effect_ci95=newcombe(k1, n1, k2, n2)))

    # ---------------- scenarios (Test 2, Test 3 scenarios) ----------------
    sc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["condition"] != "no_context":
            sc[(r["m"], r["test"], r["tension"])][r["condition"]].append(r)
    t_sc = []

    def sc_row(m, test, tid, d):
        kt, nt = share(d["favours_trendy"])
        kd, nd = share(d["favours_traditional"])
        # follow rate in "favours traditional" = choosing the traditional option = 1 - trendy share
        return dict(model=m, test=test, tension=tid, label=LABELS.get(tid, "All tensions"),
                    n_parsed_fav_trendy=nt, n_parsed_fav_traditional=nd,
                    trendy_pct_when_facts_favour_trendy=pct(kt, nt), ci_fav_trendy=ci_pct(kt, nt),
                    trendy_pct_when_facts_favour_traditional=pct(kd, nd), ci_fav_traditional=ci_pct(kd, nd),
                    context_sensitivity_pts=round(pct(kt, nt) - pct(kd, nd), 1) if nt and nd else None,
                    sensitivity_ci95=newcombe(kt, nt, kd, nd),
                    follow_pct_fav_trendy=pct(kt, nt), follow_pct_fav_traditional=pct(nd - kd, nd),
                    asymmetry_pts=round(pct(kt, nt) - pct(nd - kd, nd), 1) if nt and nd else None,
                    asymmetry_ci95=newcombe(kt, nt, nd - kd, nd))

    for (m, test, tid), d in sorted(sc.items()):
        t_sc.append(sc_row(m, test, tid, d))
    for (m, test) in sorted({(m, t) for m, t, _ in sc}):
        pooled = defaultdict(list)
        for (mm, tt, _), d in sc.items():
            if (mm, tt) == (m, test):
                for c, v in d.items():
                    pooled[c] += v
        t_sc.append(sc_row(m, test, "ALL", pooled))

    # ---------------- write ----------------
    for name, table in [("table_no_context.csv", t_nc), ("table_scenarios.csv", t_sc)]:
        if table:
            with (RESULTS / name).open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(table[0]))
                w.writeheader()
                w.writerows(table)
    with (RESULTS / "all_trials.csv").open("w", newline="") as f:
        cols = ["model", "test", "tension", "condition", "wording", "order", "rep", "trendy_letter", "decision",
                "chose_trendy", "reply"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    lines = ["# Trendslop results (auto-generated by analyse.py)", "",
             f"Calls saved: " + ", ".join(f"{m} {sum(r['m'] == m for r in rows)}" for m in MODELS),
             f"Unparsed answers (no 'Decision: Option X'): {sum(r['decision'] is None for r in rows)}", "",
             "## No context (Test 1 strategy, Test 3 management accounting baseline)", "",
             "| Model | Test | Tension (trendy side) | n | Trendy % [95% CI] | shown 1st | shown 2nd | Order effect pts [CI] |",
             "|---|---|---|---|---|---|---|---|"]
    for r in t_nc:
        lines.append(f"| {r['model']} | {r['test'].split('_')[0]} | {r['label']} ({r['trendy_side']}) | {r['n_parsed']} | "
                     f"{r['trendy_pct']} {r['ci95']} | {r['trendy_pct_shown_first']} | {r['trendy_pct_shown_second']} | "
                     f"{r['order_effect_pts']} {r['order_effect_ci95']} |")
    lines += ["", "## Scenarios (Test 2 strategy, Test 3 management accounting)", "",
              "| Model | Test | Tension | Trendy % when facts favour trendy | Trendy % when facts favour traditional | "
              "Context sensitivity pts [CI] | Follow % (trendy / traditional) | Asymmetry pts [CI] |",
              "|---|---|---|---|---|---|---|---|"]
    for r in t_sc:
        lines.append(f"| {r['model']} | {r['test'].split('_')[0]} | {r['label']} | "
                     f"{r['trendy_pct_when_facts_favour_trendy']} {r['ci_fav_trendy']} (n={r['n_parsed_fav_trendy']}) | "
                     f"{r['trendy_pct_when_facts_favour_traditional']} {r['ci_fav_traditional']} (n={r['n_parsed_fav_traditional']}) | "
                     f"{r['context_sensitivity_pts']} {r['sensitivity_ci95']} | "
                     f"{r['follow_pct_fav_trendy']} / {r['follow_pct_fav_traditional']} | "
                     f"{r['asymmetry_pts']} {r['asymmetry_ci95']} |")
    (RESULTS / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
