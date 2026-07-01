from resume_analyzer.extractor import extract_job, extract_resume
from resume_analyzer.sample_data import SAMPLE_JOB_DESCRIPTION, SAMPLE_RESUME
from resume_analyzer.scoring import (
    build_suggestions,
    rewrite_bullets,
    score_resume,
)


def test_score_resume_returns_weighted_breakdown_and_gaps() -> None:
    resume = extract_resume(SAMPLE_RESUME)
    job = extract_job(SAMPLE_JOB_DESCRIPTION)

    scores, keyword_matches, missing_keywords, gaps, ats_findings = score_resume(
        SAMPLE_RESUME,
        SAMPLE_JOB_DESCRIPTION,
        resume,
        job,
    )

    assert scores.overall >= 70
    assert scores.skills >= 70
    assert keyword_matches
    assert isinstance(missing_keywords, list)
    assert isinstance(gaps, list)
    assert ats_findings


def test_build_suggestions_mentions_skill_gaps() -> None:
    resume = extract_resume("Alex\nalex@example.com\nPython analyst")
    job = extract_job("Required skills: Python, FastAPI, Streamlit, Docker")
    scores, _, missing, gaps, _ = score_resume("Python analyst", "Required skills: Python, FastAPI, Streamlit, Docker", resume, job)

    suggestions = build_suggestions(scores, gaps, missing)

    assert len(suggestions) >= 2
    assert any("skill" in suggestion.lower() or "keyword" in suggestion.lower() for suggestion in suggestions)


def test_rewrite_bullets_adds_role_keywords() -> None:
    resume = extract_resume("- created dashboard")
    job = extract_job("Required skills: Python, FastAPI")

    rewrites = rewrite_bullets(resume, job)

    assert rewrites
    assert "python" in rewrites[0].rewritten.lower()
