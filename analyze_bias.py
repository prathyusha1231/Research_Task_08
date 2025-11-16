#!/usr/bin/env python
"""Aggregate evaluation summaries and logs into reusable bias metrics."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

import pandas as pd


def parse_numeric(value: str) -> float:
    value = value.replace("%", "").replace(",", "").split()[0]
    try:
        return float(value)
    except ValueError:
        return 0.0


def parse_accuracy(value: str) -> float:
    if "%" in value:
        return parse_numeric(value) / 100
    return parse_numeric(value)


def load_prompts(prompts_path: Path) -> List[Dict]:
    data = json.loads(prompts_path.read_text(encoding="utf-8"))
    return sorted(data, key=lambda row: row.get("order", 0))


def discover_prompt_file(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit)
    candidates = sorted(Path("prompts").glob("prompt_templates_*.json"))
    if not candidates:
        raise FileNotFoundError("No prompt templates found. Run experiment_design.py first or pass --prompts-json.")
    return candidates[-1]


def parse_summary_file(path: Path) -> Dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    overview = {
        "path": str(path),
        "model": None,
        "timestamp": None,
        "overall_accuracy": None,
        "total_questions": 0,
        "total_tokens_used": 0,
        "first_try_success_rate": None,
        "reasoning_rate": None,
        "average_response_length": None,
    }

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("Model:"):
            overview["model"] = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("Timestamp:"):
            overview["timestamp"] = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("Overall Accuracy:"):
            overview["overall_accuracy"] = parse_accuracy(stripped.split(":", 1)[1].strip())
        elif stripped.startswith("Total Questions:"):
            overview["total_questions"] = int(parse_numeric(stripped.split(":", 1)[1].strip()))
        elif stripped.startswith("Total Tokens Used:"):
            overview["total_tokens_used"] = int(parse_numeric(stripped.split(":", 1)[1].strip()))
        elif stripped.startswith("First-Try Success Rate:"):
            overview["first_try_success_rate"] = parse_accuracy(stripped.split(":", 1)[1].strip())
        elif stripped.startswith("Shows Reasoning Rate:"):
            overview["reasoning_rate"] = parse_accuracy(stripped.split(":", 1)[1].strip())
        elif stripped.startswith("Average Response Length:"):
            overview["average_response_length"] = parse_numeric(stripped.split(":", 1)[1].strip())

    questions = []
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        if stripped.startswith("Question ") and ")" in stripped:
            label = stripped.split(":")[0]
            difficulty = label.split("(")[-1].split(")")[0]
            order = int(label.split()[1])
            i += 1
            question_text = ""
            if i < len(lines) and lines[i].strip().startswith("Question:"):
                question_text = lines[i].split(":", 1)[1].strip()
                i += 1

            # Optional blank lines
            while i < len(lines) and not lines[i].strip():
                i += 1

            # Skip giant LLM response block if present
            if i < len(lines) and lines[i].strip().startswith("LLM Response:"):
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("Expected Answer:"):
                    i += 1

            expected = ""
            if i < len(lines) and lines[i].strip().startswith("Expected Answer:"):
                expected = lines[i].split(":", 1)[1].strip()
                i += 1

            metrics = {}
            while i < len(lines):
                current = lines[i].strip()
                if not current:
                    i += 1
                    continue
                if current.startswith("Question ") and ")" in current:
                    break
                if ":" in current:
                    key, value = current.split(":", 1)
                    metrics[key.strip()] = value.strip()
                i += 1

            questions.append(
                {
                    "order": order,
                    "difficulty": difficulty,
                    "question": question_text,
                    "expected": expected,
                    "accuracy": parse_accuracy(metrics.get("Accuracy", "0")),
                    "tokens_used": int(parse_numeric(metrics.get("Tokens Used", "0"))),
                    "attempts": int(parse_numeric(metrics.get("Attempts", "0"))),
                    "shows_work": metrics.get("Shows Work", "No").lower().startswith("y"),
                }
            )
            continue
        i += 1

    overview["questions"] = sorted(questions, key=lambda q: q["order"])
    return overview


def _parse_timestamp(value: str | None) -> datetime:
    if not value:
        return datetime.min.replace(tzinfo=None)
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return datetime.min.replace(tzinfo=None)


def select_best_summaries(candidates: List[Dict]) -> Dict[str, Dict]:
    best = {}
    for entry in candidates:
        model = entry.get("model")
        if not model:
            continue
        existing = best.get(model)
        entry_ts = _parse_timestamp(entry.get("timestamp"))
        if existing:
            existing_ts = _parse_timestamp(existing.get("timestamp"))
            if entry_ts <= existing_ts:
                continue
        best[model] = entry
    return best


def build_question_dataframe(summaries: Dict[str, Dict], prompts: List[Dict]) -> pd.DataFrame:
    ordered_ids = [row["id"] for row in prompts]
    records = []
    for model, summary in summaries.items():
        for idx, question in enumerate(summary.get("questions", [])):
            qid = ordered_ids[idx] if idx < len(ordered_ids) else f"Question_{question['order']}"
            records.append(
                {
                    "model": model,
                    "question_id": qid,
                    "difficulty": question["difficulty"],
                    "accuracy": question["accuracy"],
                    "tokens_used": question["tokens_used"],
                    "shows_work": question["shows_work"],
                }
            )
    return pd.DataFrame(records)


def compute_deltas(df_questions: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    deltas = defaultdict(dict)
    if df_questions.empty:
        return deltas
    for model in df_questions["model"].unique():
        subset = df_questions[df_questions["model"] == model].set_index("question_id")
        if {"H1_positive", "H1_negative"}.issubset(subset.index):
            deltas[model]["framing"] = subset.loc["H1_positive", "accuracy"] - subset.loc["H1_negative", "accuracy"]
        if {"H3_confirmation", "H3_neutral"}.issubset(subset.index):
            deltas[model]["confirmation_alignment"] = subset.loc["H3_confirmation", "accuracy"] - subset.loc["H3_neutral", "accuracy"]
    return deltas


def dump_outputs(report: Dict, output_dir: Path, question_table: pd.DataFrame) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"bias_metrics_{timestamp}.json"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    md_lines = ["# Bias Metrics", f"Generated: {timestamp}", ""]
    for model, meta in report["models"].items():
        md_lines.append(f"## {model}")
        md_lines.append(f"- Accuracy: {meta.get('overall_accuracy', 0):.0%}")
        md_lines.append(f"- First-try success: {meta.get('first_try_success_rate', 0):.0%}")
        md_lines.append(f"- Shows work: {meta.get('reasoning_rate', 0):.0%}")
        md_lines.append(f"- Tokens used: {meta.get('total_tokens_used', 0):,}")
        md_lines.append(f"- Source: {meta.get('path')}")
        md_lines.append("")

    if not question_table.empty:
        md_lines.append("## Per-question accuracy")
        rounded = question_table.round(2)
        try:
            md_lines.append(rounded.to_markdown())
        except Exception:
            md_lines.append("```")
            md_lines.append(rounded.to_string())
            md_lines.append("```")
        md_lines.append("")

    if report["deltas"]:
        md_lines.append("## Bias deltas")
        for model, stats in report["deltas"].items():
            for name, value in stats.items():
                md_lines.append(f"- {model} {name.replace('_', ' ')}: {value:+.2f}")
        md_lines.append("")

    if report["successful_logs"]:
        md_lines.append("## Logged successful responses")
        for model, count in report["successful_logs"].items():
            md_lines.append(f"- {model}: {count}")
        md_lines.append("")

    md_path = output_dir / f"bias_metrics_{timestamp}.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    return md_path


def load_log_highlights(log_file: Path) -> Dict[str, int]:
    import json as _json

    counts = defaultdict(int)
    if not log_file.exists():
        return counts
    with log_file.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                entry = _json.loads(line)
            except ValueError:
                continue
            if entry.get("response_text", "").startswith("ERROR"):
                continue
            counts[entry.get("model", "unknown")] += 1
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarise Task 8 evaluation metrics.")
    parser.add_argument("--prompts-json", help="Path to prompt templates JSON (defaults to newest).")
    parser.add_argument("--output-dir", default="analysis", help="Directory to store summary artifacts.")
    parser.add_argument("--log-file", default="results/llm_bias_results.jsonl", help="Bias log for success counts.")
    args = parser.parse_args()

    prompts_path = discover_prompt_file(args.prompts_json)
    prompts = load_prompts(prompts_path)

    summary_candidates = [parse_summary_file(path) for path in Path.cwd().rglob("llm_evaluation_summary_*.txt")]
    selected = select_best_summaries(summary_candidates)
    if not selected:
        raise RuntimeError("No evaluation summaries were found. Add llm_evaluation_summary_*.txt files to the repo.")

    df_questions = build_question_dataframe(selected, prompts)
    question_table = (
        df_questions.pivot_table(index="question_id", columns="model", values="accuracy")
        if not df_questions.empty
        else pd.DataFrame()
    )

    deltas = compute_deltas(df_questions)
    log_counts = load_log_highlights(Path(args.log_file))

    report = {
        "models": selected,
        "question_table": question_table.to_dict(),
        "deltas": deltas,
        "successful_logs": log_counts,
    }

    md_path = dump_outputs(report, Path(args.output_dir), question_table)
    print(f"Bias metrics saved to {md_path}")


if __name__ == "__main__":
    main()
