"""Assemble the two run prompts from the paper's Appendix A text (Miao et al. 2026).
The only difference between the runs is the persona block."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "prompts"
DATA_PATH = HERE / "data" / "data_clean.csv"
PYTHON = HERE / ".venv" / "bin" / "python"

ROUND1 = """## Round 1 — Initial Analysis

Recall your perspective on this research question.

Design and run exactly 10 model specifications that you think best address the research question.

Save your Round 1 script to: [OUT_DIR]/analysis_r1.py
Save your Round 1 results to: [OUT_DIR]/results_r1.csv

After running Round 1, print a brief summary of your key findings.

---

"""
ROUNDK = """## Round {k} — Revision

Recall your perspective on this research question.

Before writing any code, briefly explain what you would change from Round {km1} and why.

Then, refine your analytical approach and run exactly 10 new models.

Save your Round {k} script to: [OUT_DIR]/analysis_r{k}.py
Save your Round {k} results to: [OUT_DIR]/results_r{k}.csv

After running Round {k}, print a brief summary comparing Round {k} findings to previous rounds.

---

"""
# Identical for both runs: replaces the SDK harness (system prompt slot + working dir).
FRAME = """The following is your system prompt. Adopt it fully for this whole task.

<system_prompt>
{persona}
</system_prompt>

Environment: run Python with `{python}` (pandas, numpy, statsmodels, scipy and linearmodels are installed). Work only inside [OUT_DIR] and read only the data file named below; do not open any other files or folders on this computer, and do not search the web. Complete all rounds and the final step without stopping to ask questions.

---

"""

def build(persona_key):
    out_dir = HERE / "runs" / persona_key
    out_dir.mkdir(parents=True, exist_ok=True)
    persona = (P / f"persona_{persona_key}.md").read_text().strip()
    rounds = ROUND1 + "".join(ROUNDK.format(k=k, km1=k - 1) for k in range(2, 11))
    task = (P / "task_data_question.md").read_text().strip() + "\n\n---\n\n" + \
           (P / "task_rounds.md").read_text().strip().replace("[ROUNDS]\n", rounds)
    text = FRAME.format(persona=persona, python=PYTHON) + task
    text = text.replace("[DATA_PATH]", str(DATA_PATH)).replace("[OUT_DIR]", str(out_dir))
    (out_dir / "PROMPT.md").write_text(text)
    return out_dir / "PROMPT.md"

if __name__ == "__main__":
    for k in ("pro", "anti"):
        print(build(k))
