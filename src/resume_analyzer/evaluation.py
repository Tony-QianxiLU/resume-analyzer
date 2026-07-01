from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean

from resume_analyzer.models import AnalysisRequest
from resume_analyzer.service import ResumeAnalyzer


@dataclass(frozen=True)
class EvaluationCase:
    id: str
    resume_text: str
    job_description_text: str
    expected_skills: list[str]
    expected_missing_skills: list[str]
    minimum_score: int


@dataclass(frozen=True)
class EvaluationResult:
    id: str
    overall_score: int
    detected_skills: list[str]
    missing_skills: list[str]
    latency_ms: float
    skill_detection_passed: bool
    gap_detection_passed: bool
    score_threshold_passed: bool
    suggestion_coverage_passed: bool
    passed: bool


@dataclass(frozen=True)
class EvaluationSummary:
    total_cases: int
    passed_cases: int
    skill_detection_rate: float
    gap_detection_rate: float
    score_threshold_rate: float
    suggestion_coverage_rate: float
    overall_pass_rate: float
    average_latency_ms: float


@dataclass(frozen=True)
class EvaluationReport:
    summary: EvaluationSummary
    results: list[EvaluationResult]


def load_evaluation_cases(path: Path) -> list[EvaluationCase]:
    cases: list[EvaluationCase] = []
    with path.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            payload = json.loads(stripped)
            try:
                cases.append(
                    EvaluationCase(
                        id=payload["id"],
                        resume_text=payload["resume_text"],
                        job_description_text=payload["job_description_text"],
                        expected_skills=list(payload["expected_skills"]),
                        expected_missing_skills=list(payload["expected_missing_skills"]),
                        minimum_score=int(payload["minimum_score"]),
                    )
                )
            except KeyError as error:
                raise ValueError(f"Missing required field on line {line_number}: {error}") from error
    return cases


def evaluate(cases: list[EvaluationCase], analyzer: ResumeAnalyzer | None = None) -> EvaluationReport:
    service = analyzer or ResumeAnalyzer()
    results: list[EvaluationResult] = []
    for case in cases:
        started_at = time.perf_counter()
        response = service.analyze(
            AnalysisRequest(
                resume_text=case.resume_text,
                job_description_text=case.job_description_text,
            )
        )
        latency_ms = (time.perf_counter() - started_at) * 1000
        detected_skills = response.extracted_resume.skills
        missing_skills = [gap.skill for gap in response.skill_gaps]
        skill_detection_passed = all(skill in detected_skills for skill in case.expected_skills)
        gap_detection_passed = all(skill in missing_skills for skill in case.expected_missing_skills)
        score_threshold_passed = response.scores.overall >= case.minimum_score
        suggestion_coverage_passed = len(response.improvement_suggestions) >= 2 and bool(
            response.rewritten_bullets
        )
        passed = (
            skill_detection_passed
            and gap_detection_passed
            and score_threshold_passed
            and suggestion_coverage_passed
        )
        results.append(
            EvaluationResult(
                id=case.id,
                overall_score=response.scores.overall,
                detected_skills=detected_skills,
                missing_skills=missing_skills,
                latency_ms=latency_ms,
                skill_detection_passed=skill_detection_passed,
                gap_detection_passed=gap_detection_passed,
                score_threshold_passed=score_threshold_passed,
                suggestion_coverage_passed=suggestion_coverage_passed,
                passed=passed,
            )
        )
    return EvaluationReport(summary=summarize(results), results=results)


def summarize(results: list[EvaluationResult]) -> EvaluationSummary:
    total = len(results)
    if total == 0:
        return EvaluationSummary(0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    passed_cases = sum(result.passed for result in results)
    return EvaluationSummary(
        total_cases=total,
        passed_cases=passed_cases,
        skill_detection_rate=_pass_rate(results, "skill_detection_passed"),
        gap_detection_rate=_pass_rate(results, "gap_detection_passed"),
        score_threshold_rate=_pass_rate(results, "score_threshold_passed"),
        suggestion_coverage_rate=_pass_rate(results, "suggestion_coverage_passed"),
        overall_pass_rate=passed_cases / total,
        average_latency_ms=mean(result.latency_ms for result in results),
    )


def render_markdown_report(report: EvaluationReport) -> str:
    summary = report.summary
    lines = [
        "# Resume Analyzer Evaluation Report",
        "",
        "## Summary",
        "",
        f"- Total cases: {summary.total_cases}",
        f"- Passed cases: {summary.passed_cases}",
        f"- Skill detection rate: {summary.skill_detection_rate:.0%}",
        f"- Gap detection rate: {summary.gap_detection_rate:.0%}",
        f"- Score threshold rate: {summary.score_threshold_rate:.0%}",
        f"- Suggestion coverage rate: {summary.suggestion_coverage_rate:.0%}",
        f"- Overall pass rate: {summary.overall_pass_rate:.0%}",
        f"- Average latency: {summary.average_latency_ms:.1f} ms",
        "",
        "## Case Results",
        "",
        "| Case | Skills | Gaps | Score | Suggestions | Latency | Overall score |",
        "| --- | --- | --- | --- | --- | ---: | ---: |",
    ]
    for result in report.results:
        lines.append(
            "| "
            f"{result.id} | "
            f"{_status(result.skill_detection_passed)} | "
            f"{_status(result.gap_detection_passed)} | "
            f"{_status(result.score_threshold_passed)} | "
            f"{_status(result.suggestion_coverage_passed)} | "
            f"{result.latency_ms:.1f} ms | "
            f"{result.overall_score} |"
        )
    return "\n".join(lines) + "\n"


def write_reports(report: EvaluationReport, json_path: Path, markdown_path: Path) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    markdown_path.write_text(render_markdown_report(report), encoding="utf-8")


def _pass_rate(results: list[EvaluationResult], field: str) -> float:
    return sum(bool(getattr(result, field)) for result in results) / len(results)


def _status(passed: bool) -> str:
    return "PASS" if passed else "FAIL"
