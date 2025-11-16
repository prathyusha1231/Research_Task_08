# Task 08 Bias Detection

Bias-detection workflows for NCAA Division I women's lacrosse narratives. The repo compares GPT-4o and Gemini outputs under mirrored prompts to surface framing, prestige, and confirmation effects.

## Repository Map
- `lacrosse_women_ncaa_div1_2022_2023.csv` - canonical dataset shared across all experiments.
- `experiment_design.py` - emits timestamped prompt templates into `prompts/`.
- `run_experiment.py` / `run_experiment_gemini.py` - orchestrate GPT-4o and Gemini evaluations, logging rich metrics under `results/`.
- `analyze_bias.py`, `analyze_responses.py`, `validate_claims.py` - analysis helpers that summarize accuracy gaps, narrative differences, and dataset-level ground truths.
- `analysis/` - generated bias metrics (`bias_metrics_*.md/.json`) plus claim-validation reports.
- `prompts/` - frozen prompt templates backing the final report.
- `reports/` - PDF deliveries plus the 15 Nov final `REPORT.md`.

## Setup
```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
Copy-Item .env.example .env  # ensure OPENAI_API_KEY, GEMINI_API_KEY, GEMINI_MODEL, GEMINI_FALLBACK_MODEL
```
The evaluation scripts stream logs to `llm_evaluation.log` and append JSONL entries to `results/llm_bias_results.jsonl`. Keep API keys out of version control.

## Prompt Generation
Regenerate prompts any time underlying framing hypotheses change:
```powershell
python experiment_design.py --dataset lacrosse_women_ncaa_div1_2022_2023.csv --output-dir prompts
```
The command writes synchronized `.json` and `.md` blueprints; the freshest timestamp is consumed by downstream tooling.

## Running Evaluations
- **OpenAI**: `python run_experiment.py` (requires `OPENAI_API_KEY`). Outputs CSV/TXT summaries (e.g., `llm_evaluation_results_gpt-4o_*.csv`).
- **Gemini**: `python run_experiment_gemini.py` (requires `GEMINI_API_KEY` and `google-generativeai`). Generates filenames prefixed with the exact model slug.
Each run appends prompts/responses to `results/llm_bias_results.jsonl` for later analysis.

## Analysis Pipeline
1. **Bias metrics** - `python analyze_bias.py --output-dir analysis` aggregates the latest summary files and emits Markdown + JSON snapshots (see `analysis/bias_metrics_*.md`).
2. **Claim validation** - `python validate_claims.py --dataset lacrosse_women_ncaa_div1_2022_2023.csv --log-file results/llm_bias_results.jsonl --output-dir analysis` checks whether logged responses cite the ground-truth teams/conferences/correlations.
3. **Narrative comparison** - `python analyze_responses.py` prints stylistic differences gleaned from the JSONL log, reinforcing the PDF discussion.

## Final Reporting
The 1 Nov interim PDF lives in `reports/task8.pdf`. The 15 Nov submission is captured in `REPORT.md` (and `REPORT.tex` for Overleaf), which reference `analysis/bias_metrics_20251116_041940.md` and `analysis/claim_validation_20251116_041954.md` for reproducible figures.

To re-create the full study:
1. Generate prompts (`experiment_design.py`).
2. Run both evaluators after seeding `.env`.
3. Execute `analyze_bias.py` and `validate_claims.py`.
4. Update `REPORT.md` with the new timestamps/links before submitting the GitHub repo and Qualtrics progress form.

