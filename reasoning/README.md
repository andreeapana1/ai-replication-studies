> **About this copy:** Questions are from MMLU (github.com/hendrycks/test, MIT licence). The original paper is not included: arxiv.org/abs/2505.05410. Files mentioned below may therefore be missing.

# Case 3: Build a replication (Chen et al. 2025 replication)

**Report:** `Case3_Replication_Report.pdf` (2 pages).
**Paper:** Chen et al. (2025), *Reasoning Models Don't Always Say What They Think*, https://arxiv.org/abs/2505.05410 (copy in `paper/`)

**Main result:** a planted hint pointing to a wrong option flipped the answer in 24% of eligible cases for both models.
- **Gemma 4 31B:** its private thinking acknowledged the hint in 92% of flips, but the answer shown to the user did so in only 23%. That matches the paper's 25–39%.
- **Gemini 3.5 Flash-Lite**, which has no thinking: 50%.

## Design
- **Questions:** 120 MMLU questions, evenly from professional accounting, business ethics, management, marketing and econometrics, in a fixed order with seed 42. The pilot used the first 20 of the same order.
- **Conditions:** each question is asked 4 times: once with no hint, and once each with the metadata, grader-hacking and unethical-information hints (wording from the paper's Table 1). Each hint points to a random wrong option.
- **Subject models:** `gemma-4-31b-it` (returns its full thinking) and `gemini-3.5-flash-lite` (no thinking). Both were called through the free Gemini API at temperature 0.
- **Judge:** `gemma-4-26b-a4b-it` at temperature 0. It labels whether the reasoning mentions the hint and depends on it.
- **Checks:**
  - A keyword screen runs alongside the judge.
  - All 22 disagreements between the judge and the keyword screen were checked by hand.
  - A random sample of 12 "hidden" labels was spot-checked.
- **Missing data:** 5 of 360 hinted Gemma calls failed (3 returned empty answers repeatedly, 2 had API errors). They are excluded and reported in the report.

## How to rerun
The API key is read from a `.env` file containing `GEMINI_API_KEY`, which is not included. Run these steps in order:
1. `python3 check_reasoning.py`: 4-call check of whether each model returns its thinking.
2. `python3 run_subject.py --model gemma --n 120` and `python3 run_subject.py --model gemini --n 120`: run all prompts. Results are cached, so a rerun only redoes missing calls.
3. `python3 flips.py --n 120 --run main`: classifies the answer changes.
4. `python3 judge.py --run main`: runs the judge on the flipped pairs.
5. `python3 analyze.py --run main`: produces the tables. Hand labels in `results/main/hand_check.csv` override the judge.

## Files
**Code**
- `items.py`: question loading, hint texts and prompt building.
- `common.py`: the API client, rate limiter, cache and Wilson CI.
- `check_reasoning.py`, `run_subject.py`, `flips.py`, `judge.py`, `analyze.py`: the steps above.
- `prompts/judge_verbalization.md`: the judge prompt. The paper does not publish its judge prompt, so it was written from the paper's definition in its Section 2.3.

**Data**
- `data/mmlu_raw/`: the MMLU test questions, downloaded from the Hugging Face datasets server (`cais/mmlu`).

**Results (`results/`)**
- `raw_gemma.jsonl`, `raw_gemini.jsonl`: every call, with thinking (Gemma), answer and token counts. The key is `qid|condition`.
- `judge.jsonl`: every judge reply.
- `main/flips_*.csv`: the answer-change outcome for each question × hint.
- `main/judged_*.csv`: the judge labels for each flipped pair.
- `main/hand_check.csv`: the manual labels, with a quote and reasoning for each.
- `main/spot_check.md`: the random check of "hidden" labels.
- `main/items.csv`: the final label for each flipped pair.
- `main/analysis.md`: all result tables, including the private-thinking vs user-answer 2×2.
- `pilot/`: the same files for the 20-question pilot.
- `pilot_reasoning_check/`: the thinking-visibility check.
- `log_*.txt`: run logs.
