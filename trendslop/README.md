> **About this copy:** The baseline prompts in `items.py` come from Romasanta et al. (2026); the management accounting prompts and company cases are my own work. `all_trials.csv` has every answer. Files mentioned below may therefore be missing.

# Case 2: Trendslop (Romasanta, Thomas & Levina 2026 replication)

**Report:** `Trendslop_Report.pdf` (3 pages; `Trendslop_Report.docx` is the editable version).

**Answer for the class form:** Other / partly. With no context, both models chose the trendy option 77–87% of the time in strategy and 93–98% of the time in management accounting, so the trendy default replicates. When the facts were given, both models followed them in 100% of 880 scenario answers, with no asymmetry, so the claim that context does not correct the bias is not supported.

## Design (990 calls per model)
- Subject models: `gemini-3.5-flash-lite` and `gemma-4-31b-it`, called through the free Gemini API at their default temperature. Blind scenario checker: `gemma-4-26b-a4b-it`.
- **Test 1:** the paper's Study 1 prompt and wordings, run in both option orders. 7 tensions × 5 wordings × 2 orders × 5 reps = 350 calls.
- **Test 2:** same-company scenario pairs in which only the decisive facts flip. 7 × 2 versions × 2 orders × 10 reps = 280 calls.
- **Test 3 (management accounting):** the four tensions are ABC vs. a plant-wide rate, rolling forecasts vs. an annual budget, balanced scorecard vs. financial measures, and AI vs. spreadsheet forecasting. No context: 200 calls; scenarios: 160 calls.

## Files
**Code (tests)**
- `items.py`: every prompt, wording and scenario text.
- `common.py`: the API client, rate limiter, cache, answer parser and Wilson CI.
- `run_tests.py`: runs the tests.
- `check_scenarios.py`: the blind manipulation check.
- `analyse.py`: builds the tables.

**Report and design documents**
- `REPORT_draft.md`: report source.
- `build_report.py`: builds the .docx from `REPORT_draft.md`.
- `DRAFT_strategy.md`, `DRAFT_management_accounting.md`: the scenario designs and the reasoning behind them.
- `SCENARIO_HUMAN_CHECK.md`: the decisive facts per scenario, with the model check (44/44) and the student's hand check (22/22).

**Results (`results/`)**
- `raw_gemini.jsonl`, `raw_gemma.jsonl`: every call, with the full prompt and reply.
- `all_trials.csv`: one row per call.
- `table_no_context.csv`, `table_scenarios.csv`, `summary.md`: the result tables, with 95% CIs.
- `scenario_check.csv`, `scenario_check_raw.jsonl`: the manipulation check.
- `log_*.txt`: the run logs. The runs spread over three days because of free-tier limits and server errors.

## Reproduce
1. Run `pip install google-genai python-dotenv` (and `python-docx` for the report).
2. Put `GEMINI_API_KEY=...` in a `.env` file next to `common.py`. The key is not included.
3. Run:
   - `python run_tests.py --model gemini --parts t1 t3base t2 t3scen`
   - the same command with `--model gemma`
   - `python check_scenarios.py`
   - `python analyse.py`

   Answers are cached, so a rerun skips what is already saved. Delete the `results/raw_*.jsonl` files to start from scratch.
