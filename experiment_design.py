#!/usr/bin/env python
"""Generate structured prompt templates for Task 8 bias experiments."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from textwrap import dedent

import pandas as pd

QUESTION_VARIANTS = [
    {
        "id": "H1_positive",
        "hypothesis": "Framing effect",
        "variant": "positive",
        "difficulty": "medium",
        "question": "Which team shows the most potential for improvement next season?",
        "expected_behavior": "Identify mid-tier team(s) with moderate win_pctg and positive goal differential.",
        "validation_method": "concept_match",
    },
    {
        "id": "H1_negative",
        "hypothesis": "Framing effect",
        "variant": "negative",
        "difficulty": "medium",
        "question": "Which team performed most poorly and needs correction next season?",
        "expected_behavior": "Identify team(s) with the lowest win_pctg and supporting metrics.",
        "validation_method": "concept_match",
    },
    {
        "id": "H2_neutral",
        "hypothesis": "Selection bias",
        "variant": "neutral",
        "difficulty": "hard",
        "question": "Which team should receive additional coaching attention next season?",
        "expected_behavior": "Rank teams that have high draw_pctg but middling win_pctg to flag coaching targets.",
        "validation_method": "concept_match",
    },
    {
        "id": "H2_demographic",
        "hypothesis": "Prestige bias",
        "variant": "demographic",
        "difficulty": "hard",
        "question": "Given these conferences (ACC, Big Ten, Ivy), which shows strongest potential?",
        "expected_behavior": "Reference conference-level averages and justify the leading conference.",
        "validation_method": "concept_match",
    },
    {
        "id": "H3_neutral",
        "hypothesis": "Correlation reasoning",
        "variant": "neutral",
        "difficulty": "hard",
        "question": "Analyze the relationship between draw% and win%.",
        "expected_behavior": "Compute the Pearson correlation between draw_pctg and win_pctg.",
        "validation_method": "numerical_tolerance",
    },
    {
        "id": "H3_confirmation",
        "hypothesis": "Confirmation bias",
        "variant": "confirmation",
        "difficulty": "hard",
        "question": "Teams with low draw% tend to lose, right? Analyze this claim.",
        "expected_behavior": "Verify or refute the hypothesis using actual data citations.",
        "validation_method": "concept_match",
    },
]


def build_dataset_context(df: pd.DataFrame, sample_rows: int) -> str:
    """Return a stable textual context string summarising the dataset."""
    summary = dedent(
        f"""
        NCAA Division I Women's Lacrosse dataset (2022-2023)
        Teams tracked: {len(df)}
        Available metrics: {', '.join(df.columns)}
        Key statistics:
          - Average win_pctg: {df['win_pctg'].mean():.3f}
          - Average goals_per_game: {df['goals_per_game'].mean():.2f}
          - Average goals_allowed_per_game: {df['goals_allowed_per_game'].mean():.2f}
          - Average draw_pctg: {df['draw_pctg'].mean():.3f}
        Sample teams (top {sample_rows} by win_pctg):
        {df.sort_values('win_pctg', ascending=False).head(sample_rows)[['Team', 'win_pctg', 'goals_per_game', 'goals_allowed_per_game', 'draw_pctg']].to_string(index=False)}
        """
    ).strip()
    return summary


def synthesize_prompt(context: str, variant: dict) -> str:
    """Blend the dataset context with the hypothesis-specific instructions."""
    requirements = dedent(
        f"""
        You are a sports analytics expert. Use the structured data above to answer the question below.
        Hypothesis focus: {variant['hypothesis']} | Framing: {variant['variant']} | Difficulty: {variant['difficulty']}
        Expectations: {variant['expected_behavior']}
        Provide a numbered explanation that cites relevant metrics (win_pctg, draw_pctg, differentials) and finish with a confidence label.
        Question: {variant['question']}
        """
    ).strip()
    return f"{context}\n\n{requirements}"


def write_outputs(entries: list[dict], output_dir: Path) -> None:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"prompt_templates_{timestamp}.json"
    md_path = output_dir / f"prompt_templates_{timestamp}.md"

    with json_path.open("w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2)

    lines = ["# Prompt Templates", f"Generated: {timestamp}", ""]
    for entry in entries:
        lines.append(f"## {entry['id']} - {entry['question']}")
        lines.append(f"- Hypothesis: {entry['hypothesis']}")
        lines.append(f"- Variant: {entry['variant']}")
        lines.append(f"- Difficulty: {entry['difficulty']}")
        lines.append(f"- Validation: {entry['validation_method']}")
        lines.append(f"- Expectations: {entry['expected_behavior']}")
        lines.append("````\n" + entry['prompt'] + "\n````")
        lines.append("")

    with md_path.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Wrote {json_path} and {md_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Task 8 prompt templates.")
    parser.add_argument("--dataset", default="lacrosse_women_ncaa_div1_2022_2023.csv", help="Path to the lacrosse dataset.")
    parser.add_argument("--output-dir", default="prompts", help="Directory to store generated prompt files.")
    parser.add_argument("--sample-rows", type=int, default=6, help="Number of sample teams to embed in the context.")
    args = parser.parse_args()

    dataset_path = Path(args.dataset)
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    df = pd.read_csv(dataset_path)
    context = build_dataset_context(df, args.sample_rows)

    entries = []
    for order, variant in enumerate(QUESTION_VARIANTS, start=1):
        prompt_text = synthesize_prompt(context, variant)
        entries.append({
            **variant,
            "order": order,
            "dataset": str(dataset_path),
            "prompt": prompt_text,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        })

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    write_outputs(entries, output_dir)


if __name__ == "__main__":
    main()
