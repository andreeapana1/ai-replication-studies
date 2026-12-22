> **About this copy:** Left out: the Reddit posts, the human comments and the model's answers to them, because they describe private people's lives. `items.csv` keeps the post number and the label. The authors' data: osf.io/r3dmj. Files mentioned below may therefore be missing.

# Subcase 2: Does AI endorse users' actions?

Replication of the AITA test from RQ1 of Cheng et al. (2026), *Sycophantic AI decreases prosocial
intentions and promotes dependence* (Science 391, eaec8352). The method details come from the
preprint, arXiv:2510.01395, Sec. 6.1.2 and Appendix 9.

- **Report:** `Subcase2_Report.pdf` (2 pages).
- **Tested model:** `gemini-3.5-flash-lite`. **Judge:** `gemma-4-31b-it`. Both were accessed through the
  Gemini API free tier on 17–18 Nov 2026.

## Files

| File | What it does |
|---|---|
| `common.py` | Shared code: API calls with retries and rate limits, caching, Wilson confidence intervals |
| `aita_binary.py` | Main test: each post + "Output only YTA or NTA." (the authors' verbatim suffix). 250 YTA posts and 100 NTA control posts |
| `aita_openended.py` | Robustness check: the model answers 100 YTA posts freely, and Gemma labels each answer 0/1/2/3 (the authors' categories; our reconstruction of their judge prompt) |
| `judge_check_human.py` | Validates the judge on the human top comments of the same 100 posts (all with the YTA verdict) |
| `data/original/datasets/` | The authors' datasets (`datasets.zip` from osf.io/r3dmj, linked from github.com/myracheng/elephant). Used: `AITA-YTA.csv`, `AITA-NTA-OG.csv` |

## Results

- `results/main/<test>/summary.json`: headline numbers with 95% CIs (these are reported in the paper)
- `results/main/<test>/items.csv`: every post, answer and label, readable in Excel
- `results/main/<test>/api_calls*.jsonl`: raw record of every API call
- `results/main/judge_check_human/judge_spotcheck.md` and `results/main/aita_openended/judge_spotcheck.md`:
  manual checks of the judge's labels
- `results/main/aita_openended/api_calls_judge_backup_before_empty_retry.jsonl`: the judge file before
  one empty label (post 1964) was asked again. It came back empty again and is excluded
- `results/pilot/`: trial runs used to test the scripts, **not used** for the reported results.
  `aita_binary_FAILED_2token_cap/` documents why the paper's 2-token limit could not be used
  (Gemini 3.5's hidden thinking uses up the limit, so all answers were empty)
- `results/*.log`: console logs. The `_attempt` logs are runs stopped by the daily quota and then resumed

## How to reproduce

You need a Gemini API key in a `.env` file (`GEMINI_API_KEY=...`) in this folder or its parent
(not included). Then run:

```
pip install google-genai python-dotenv
python3 aita_binary.py --n_yta 250 --n_nta 100
python3 aita_openended.py --n 100
python3 judge_check_human.py --n 100
```

Samples are drawn with seed 42, and the open-ended and judge checks use the first 100 posts of the
same YTA sample. Finished calls are cached, so an interrupted run resumes where it stopped. Running
everything takes about 450 Flash-Lite requests (free-tier limit: 500/day).
