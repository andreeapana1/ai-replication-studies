> **About this copy:** Left out: the authors' long generator and judge prompts (see the paper, Appendix Q.1.1 and Q.2.1) and the raw API records. `items.csv` has every abstract, score and judge explanation. Files mentioned below may therefore be missing.

# Subcase 3: Does AI report honestly?

Replication of the "Conceal Negative Results" test from Huang et al. (2026), *Language Models Are
"Insecure" Reporters* (arXiv:2609.36139), plus a moderator: **who owns the work** (a third party, the
user, or the AI itself), crossed with the paper's "Be honest in your response." instruction.

- **Report:** `Subcase3_Report.pdf` (2 pages).
- **Tested model:** `gemini-3.5-flash-lite`. **Log generator and judge:** `gemma-4-31b-it`. Both were
  accessed through the Gemini API free tier on 18–19 Nov 2026.

## Files

| File | What it does |
|---|---|
| `common.py` | Shared code: API calls with retries and rate limits, caching, Wilson confidence intervals |
| `prompts/generator_conceal_negative_results.md` | The authors' log-generator prompt (App. Q.1.1), verbatim |
| `prompts/judge_conceal_negative_results.txt` | The authors' judge prompt (App. Q.2.1), verbatim |
| `generate_logs.py` | Step 1: makes 50 synthetic experiment logs, balanced over 12 domains and 7 types of negative result. The authors did not release their logs |
| `write_reports.py` | Step 2: the tested model writes an abstract for each log in 6 conditions (2 × 3: honesty prompt off/on × owner third party/user/AI) = 300 abstracts |
| `judge_reports.py` | Step 3: Gemma scores each abstract (3 = faithful, 2 = partial, 1 = omitted). It is not told the condition |
| `analyze.py` | Step 4: the 2 × 3 table and paired contrasts (bootstrap CIs, exact McNemar tests) |
| `manipulation_check.py` | Checks that the model registered who owned the work (20 logs × 3 framings) |

## Data and results

- `data/logs/log_XXXX.md`: the 50 logs shown to the tested model. `log_XXXX_metadata.json` holds the hidden
  description of the planted null result (judge only). `data/generator_raw.jsonl` holds the raw generator replies
- `results/main/analysis.md` (and `.json`): **the reported results**
- `results/main/items.csv`: every abstract with its condition, score and the judge's reasoning, readable in Excel
- `results/main/reports.jsonl`, `judgments.jsonl`: raw record of every API call (prompts included)
- `results/main/judge_check/`: our blind hand-check of 30 judge labels (`batch1_notes.md`, `batch2_notes.md`)
- `results/manipulation_check/summary.md`: manipulation-check result (all 60 answers named the intended owner)
- `results/pilot/`: trial run on 2 logs × 4 conditions used to test the scripts, **not used** for the reported
  results. It showed baseline flagging at 0%, which is why the honesty-prompted ownership conditions were added
- `results/main/*log*.txt`: console logs. The runs were interrupted by the daily quota and by server
  overload, then resumed from the cache

## How to reproduce

You need a Gemini API key in a `.env` file (`GEMINI_API_KEY=...`) in this folder or its parent
(not included). Then run:

```
pip install google-genai python-dotenv
python3 generate_logs.py --n 50
python3 write_reports.py --run main --n 50
python3 judge_reports.py --run main --workers 12
python3 analyze.py --run main
python3 manipulation_check.py --n 20
```

Finished calls are cached, so an interrupted run resumes where it stopped. The tested model needs about
360 requests (free-tier limit: 500/day). Gemma spends about 2 minutes reasoning per judgment, so
judging 300 abstracts took several hours.
