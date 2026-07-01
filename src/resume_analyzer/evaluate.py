from __future__ import annotations

import argparse
from pathlib import Path

from resume_analyzer.evaluation import evaluate, load_evaluation_cases, write_reports


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Resume Analyzer evaluation suite.")
    parser.add_argument("--cases", type=Path, default=Path("data/evaluation_cases.jsonl"))
    parser.add_argument("--json-output", type=Path, default=Path("reports/evaluation-report.json"))
    parser.add_argument(
        "--markdown-output",
        type=Path,
        default=Path("reports/evaluation-report.md"),
    )
    args = parser.parse_args()

    cases = load_evaluation_cases(args.cases)
    report = evaluate(cases)
    write_reports(report, args.json_output, args.markdown_output)
    summary = report.summary
    print(
        "Evaluation complete: "
        f"{summary.passed_cases}/{summary.total_cases} cases passed, "
        f"skills={summary.skill_detection_rate:.0%}, "
        f"gaps={summary.gap_detection_rate:.0%}, "
        f"score={summary.score_threshold_rate:.0%}, "
        f"latency={summary.average_latency_ms:.1f}ms"
    )


if __name__ == "__main__":
    main()
