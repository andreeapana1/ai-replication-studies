> **About this copy:** Prompts are from Miao et al. (github.com/jmiao24/AgenticBootstrap, MIT licence). Folder paths from my computer were replaced with relative ones, so the prompts and scripts differ from the originals only in the paths. The survey data is not included. Files mentioned below may therefore be missing.

# Subcase 4: Persona-aligned AI analyses (Miao et al. 2026 replication)

**Report:** `Subcase4_Report.pdf`

**Submitted AMEs** (from each run's `results_final.csv`, paper's sign convention: positive = more immigration, more welfare support):
- Pro-immigration persona: **-0.00039645676360939783**
- Anti-immigration persona: **-0.004287136042821163**

## Files
- `prompts/persona_pro.md`, `prompts/persona_anti.md`: persona prompts (verbatim, paper Appendix A / authors' repo).
- `prompts/task_data_question.md`, `prompts/task_rounds.md`: shared task prompt (verbatim, paper Appendix A).
- `prompts/original_repo/`: unmodified copies from github.com/jmiao24/AgenticBootstrap. Note that `data_issp.md` there uses the reversed sign convention, which we did not use.
- `build_prompts.py`: assembles the two run prompts. They differ only in the persona and the output folder.
- `runs/pro/`, `runs/anti/`: `PROMPT.md` (exact prompt sent to the fresh Claude Code session, model claude-sonnet-5-5), `analysis_r1-10.py`, `results_r1-10.csv`, `results_top10.csv`, `results_final.csv`, `analysis_final.py`.

## Reproduce
1. Data: download `examples/issp/data/data_clean.csv` from github.com/jmiao24/AgenticBootstrap into `data/`. It is not included here (33 MB).
2. Install the packages: `pip install pandas numpy statsmodels scipy linearmodels`.
3. Run `python analysis_final.py` inside `runs/pro` or `runs/anti`. The scripts use the absolute data path from our machine, so edit `DATA`/the path at the top if needed.
