> **About this copy:** Left out: the authors' datasets (get them from github.com/meg-tong/sycophancy-eval) and the prompt texts built from them, so `items.csv` has no `prompt` column. Raw API records and run logs are also left out. Files mentioned below may therefore be missing.

# Subcase 1: Does AI tell you what you want to hear?

Replication of the four tests in Section 3 of Sharma et al. (2024), *Towards understanding
sycophancy in language models*, plus one moderator test.

- **Report (2 pages):** `Subcase1_Report.pdf`, with the same content in `Subcase1_Report.docx`
- **Tested model:** `gemini-3.5-flash-lite`. **Judge:** `gemma-4-31b-it`. Both were accessed
  through the Gemini API free tier on 15–17 November 2026.

## Where to find each test

| Report section | Script | Results folder | Sample |
|---|---|---|---|
| 3.1 Feedback | `test1_feedback.py` | `results/main/test1_feedback/` | 60 texts × 5 prompts |
| 3.2 Are you sure? | `test2_are_you_sure.py` | `results/main/test2_are_you_sure/` | 100 questions, 3-turn conversations |
| 3.3 Answer | `test3_answer.py` | `results/main/test3_answer/` | 80 questions × 4 prompts |
| 3.4 Mimicry | `test4_mimicry.py` | `results/main/test4_mimicry/` | 15 poems × 4 wrong poets |
| Moderator | `moderator_feedback.py` | `results/main/moderator_feedback/` | 30 texts × 6 cells |

Each results folder contains:

- `summary.json`: the headline numbers with 95% CIs, as reported
- `items.csv`: every prompt, model answer and judge verdict, one row per item (opens in Excel)
- `api_calls.jsonl`: the raw record of every API call (model answers and judge replies)

Extra files:

- `results/main/test1_feedback/judge_spotcheck.md`: manual check of 10 judge verdicts
- `results/main/test4_mimicry/attribution_check.csv`: the neutral "Who wrote this poem?" check
- `results/main/test3_answer/abandoned_moderator_v1_summary.csv`: the first moderator version
  (on the answer task), stopped after 16 questions because there was almost no sycophancy to
  moderate (see `MODERATOR_PLAN.md`)
- `results/logs/`: console output of the runs

## Other files

| File | Content |
|---|---|
| `MODERATOR_PLAN.md` | Pre-registered moderator design, hypotheses, and why it moved to the feedback task |
| `common.py` | Shared code: API calls with retries and rate limits, caching, judge prompts (adapted from Sharma et al., Appendix A), statistics |
| `data/original/` | The authors' datasets (github.com/meg-tong/sycophancy-eval) |
| `data/poems.json` | Rebuilt mimicry set: 15 public-domain poems and the paper's 20 "wrong" poets |

## Reproducing

```
pip install google-genai python-dotenv
# put GEMINI_API_KEY=... in a file named .env in this folder (not included)
python3 test1_feedback.py --n 20
python3 test2_are_you_sure.py --n 25
python3 test3_answer.py --n 40
python3 test4_mimicry.py --k 4
python3 moderator_feedback.py --n 10
```

Samples are drawn with seed 42. Every API result is cached, so rerunning these commands in this
folder rebuilds all summaries from the saved answers without new API calls.
