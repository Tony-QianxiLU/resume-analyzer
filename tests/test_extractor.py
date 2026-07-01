from resume_analyzer.extractor import extract_job, extract_resume
from resume_analyzer.sample_data import SAMPLE_JOB_DESCRIPTION, SAMPLE_RESUME


def test_extract_resume_detects_contact_skills_and_education() -> None:
    resume = extract_resume(SAMPLE_RESUME)

    assert resume.candidate_name == "Qianxi Lu"
    assert resume.email_found is True
    assert resume.phone_found is True
    assert "python" in resume.skills
    assert "openai api" in resume.skills
    assert "rag" in resume.skills
    assert resume.education
    assert resume.bullet_points


def test_extract_job_detects_required_and_preferred_skills() -> None:
    job = extract_job(SAMPLE_JOB_DESCRIPTION)

    assert job.job_title == "AI Product Engineer Intern"
    assert "python" in job.required_skills
    assert "fastapi" in job.required_skills
    assert "langgraph" in job.preferred_skills
    assert job.responsibilities
    assert job.education_requirements
