from fastapi.testclient import TestClient

from resume_analyzer.api import app
from resume_analyzer.sample_data import SAMPLE_JOB_DESCRIPTION, SAMPLE_RESUME


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_sample_endpoint() -> None:
    response = client.get("/sample")

    assert response.status_code == 200
    assert "resume_text" in response.json()
    assert "job_description_text" in response.json()


def test_analyze_endpoint() -> None:
    response = client.post(
        "/analyze",
        json={
            "resume_text": SAMPLE_RESUME,
            "job_description_text": SAMPLE_JOB_DESCRIPTION,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["scores"]["overall"] >= 70
    assert payload["rewritten_bullets"]
    assert payload["interview_questions"]
