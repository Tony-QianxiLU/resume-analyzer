from resume_analyzer.models import AnalysisRequest
from resume_analyzer.sample_data import SAMPLE_JOB_DESCRIPTION, SAMPLE_RESUME
from resume_analyzer.service import ResumeAnalyzer


def test_resume_analyzer_returns_complete_analysis() -> None:
    response = ResumeAnalyzer().analyze(
        AnalysisRequest(
            resume_text=SAMPLE_RESUME,
            job_description_text=SAMPLE_JOB_DESCRIPTION,
        )
    )

    assert response.scores.overall >= 70
    assert response.extracted_resume.skills
    assert response.extracted_job.required_skills
    assert response.keyword_matches
    assert response.strengths
    assert response.weaknesses
    assert response.improvement_suggestions
    assert response.rewritten_bullets
    assert "Dear Hiring Team" in response.cover_letter_draft
    assert response.interview_questions
    assert response.metadata.deterministic_fallback is True


def test_resume_analyzer_surfaces_missing_skills() -> None:
    response = ResumeAnalyzer().analyze(
        AnalysisRequest(
            resume_text="Alex\nalex@example.com\nPython analyst with SQL dashboards.",
            job_description_text="Required skills: Python, FastAPI, Streamlit, Docker, OpenAI API.",
        )
    )

    missing = {gap.skill for gap in response.skill_gaps}

    assert "fastapi" in missing
    assert "streamlit" in missing
    assert "docker" in missing
