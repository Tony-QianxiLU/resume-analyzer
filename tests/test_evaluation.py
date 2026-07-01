from pathlib import Path

from resume_analyzer.evaluation import evaluate, load_evaluation_cases, render_markdown_report


def test_load_evaluation_cases() -> None:
    cases = load_evaluation_cases(Path("data/evaluation_cases.jsonl"))

    assert len(cases) == 3
    assert cases[0].id == "strong-ai-product-match"


def test_evaluation_suite_passes_current_cases() -> None:
    cases = load_evaluation_cases(Path("data/evaluation_cases.jsonl"))

    report = evaluate(cases)

    assert report.summary.total_cases == 3
    assert report.summary.overall_pass_rate == 1.0
    assert all(result.passed for result in report.results)


def test_render_markdown_report_contains_metrics() -> None:
    cases = load_evaluation_cases(Path("data/evaluation_cases.jsonl"))
    report = evaluate(cases)

    markdown = render_markdown_report(report)

    assert "# Resume Analyzer Evaluation Report" in markdown
    assert "Skill detection rate" in markdown
    assert "| strong-ai-product-match | PASS | PASS | PASS | PASS |" in markdown
