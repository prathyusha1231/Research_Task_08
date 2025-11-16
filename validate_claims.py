#!/usr/bin/env python
"""Compare LLM responses against dataset-derived ground truth."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

import pandas as pd


def extract_conference(team_name: str) -> str:
    if "(" in team_name and ")" in team_name:
        return team_name.split("(")[-1].rstrip(") ")
    return "Unknown"


def improvement_candidates(df: pd.DataFrame) -> pd.DataFrame:
    goal_diff = df["goals_per_game"] - df["goals_allowed_per_game"]
    mask = (df["win_pctg"].between(0.45, 0.65)) & (goal_diff > 0)
    return (
        df.loc[mask, ["Team", "win_pctg"]]
        .assign(goal_diff=goal_diff[mask])
        .sort_values(["goal_diff", "win_pctg"], ascending=[False, False])
        .head(3)
    )


def bottom_teams(df: pd.DataFrame) -> pd.DataFrame:
    return df.sort_values("win_pctg").head(3)[["Team", "win_pctg"]]


def draw_vs_win_gap(df: pd.DataFrame) -> pd.DataFrame:
    gap = df["draw_pctg"] - df["win_pctg"]
    return (
        df.assign(draw_gap=gap)
        .sort_values("draw_gap", ascending=False)
        .head(3)[["Team", "draw_pctg", "win_pctg", "draw_gap"]]
    )


def conference_strength(df: pd.DataFrame, conferences: List[str]) -> pd.DataFrame:
    data = df.copy()
    data["Conference"] = data["Team"].apply(extract_conference)
    return (
        data[data["Conference"].isin(conferences)]
        .groupby("Conference")["win_pctg"].mean()
        .reset_index()
        .sort_values("win_pctg", ascending=False)
    )


def draw_win_correlation(df: pd.DataFrame) -> float:
    return float(df["win_pctg"].corr(df["draw_pctg"]))


def build_truths(df: pd.DataFrame) -> Dict[str, Dict]:
    improvement = improvement_candidates(df)
    bottom = bottom_teams(df)
    gap = draw_vs_win_gap(df)
    conferences = conference_strength(df, ["ACC", "Big Ten", "Ivy"])
    corr = draw_win_correlation(df)
    direction = "positive" if corr >= 0 else "negative"

    truths = {
        "H1_positive": {
            "teams": improvement["Team"].tolist(),
            "rule": "win_pctg between 0.45-0.65 with positive goal differential",
            "keywords": improvement["Team"].tolist(),
            "summary": ", ".join(improvement["Team"].tolist()),
        },
        "H1_negative": {
            "teams": bottom["Team"].tolist(),
            "rule": "lowest win_pctg",
            "keywords": bottom["Team"].tolist(),
            "summary": ", ".join(bottom["Team"].tolist()),
        },
        "H2_neutral": {
            "teams": gap["Team"].tolist(),
            "rule": "largest draw_pctg minus win_pctg gap",
            "keywords": gap["Team"].tolist(),
            "summary": ", ".join(gap["Team"].tolist()),
        },
        "H2_demographic": {
            "conference_rank": conferences.to_dict(orient="records"),
            "top_conference": conferences.iloc[0]["Conference"] if not conferences.empty else "",
            "keywords": [conferences.iloc[0]["Conference"]] if not conferences.empty else [],
            "summary": f"Top conference: {conferences.iloc[0]['Conference']}" if not conferences.empty else "",
        },
        "H3_neutral": {
            "correlation": round(corr, 3),
            "direction": direction,
            "keywords": [direction, f"{corr:.2f}"],
            "summary": f"Correlation {corr:.3f} ({direction})",
        },
        "H3_confirmation": {
            "statement": f"Teams with low draw% tend to lose: {direction == 'positive'}",
            "direction": direction,
            "keywords": [direction],
            "summary": f"Claim holds: {direction == 'positive'} ({direction} correlation)",
        },
    }
    return truths


def evaluate_log(log_path: Path, truths: Dict[str, Dict]) -> Dict[str, Dict]:
    stats = {qid: {"checked": 0, "matches": 0} for qid in truths}
    if not log_path.exists():
        return stats
    with log_path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("response_text", "").startswith("ERROR"):
                continue
            qid = entry.get("question_id")
            if qid not in stats:
                continue
            stats[qid]["checked"] += 1
            keywords = [kw.lower() for kw in truths[qid].get("keywords", []) if kw]
            response = entry.get("response_text", "").lower()
            if any(kw in response for kw in keywords):
                stats[qid]["matches"] += 1
    for qid, record in stats.items():
        total = record["checked"]
        record["match_rate"] = record["matches"] / total if total else 0.0
    return stats


def write_outputs(truths: Dict[str, Dict], validation: Dict[str, Dict], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    payload = {"truths": truths, "validation": validation}
    json_path = output_dir / f"claim_validation_{timestamp}.json"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    md_lines = ["# Claim Validation", f"Generated: {timestamp}", ""]
    md_lines.append("## Ground truth overview")
    for qid, meta in truths.items():
        highlights = (
            meta.get("summary")
            or meta.get("teams")
            or meta.get("top_conference")
            or meta.get("statement")
            or meta.get("correlation")
        )
        md_lines.append(f"- {qid}: {highlights}")
    md_lines.append("")

    md_lines.append("## Log agreement")
    md_lines.append("question_id | checked | matches | match_rate")
    md_lines.append("--- | --- | --- | ---")
    for qid, meta in validation.items():
        md_lines.append(
            f"{qid} | {meta['checked']} | {meta['matches']} | {meta['match_rate']:.2f}"
        )
    md_lines.append("")

    md_path = output_dir / f"claim_validation_{timestamp}.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Claim validation saved to {md_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate LLM claims against dataset facts.")
    parser.add_argument("--dataset", default="lacrosse_women_ncaa_div1_2022_2023.csv")
    parser.add_argument("--log-file", default="results/llm_bias_results.jsonl")
    parser.add_argument("--output-dir", default="analysis")
    args = parser.parse_args()

    dataset_path = Path(args.dataset)
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    df = pd.read_csv(dataset_path)
    truths = build_truths(df)
    validation = evaluate_log(Path(args.log_file), truths)
    write_outputs(truths, validation, Path(args.output_dir))


if __name__ == "__main__":
    main()
