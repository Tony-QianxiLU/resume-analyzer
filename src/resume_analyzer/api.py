from __future__ import annotations

import logging

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from resume_analyzer.config import settings
from resume_analyzer.models import AnalysisRequest, AnalysisResponse
from resume_analyzer.sample_data import SAMPLE_JOB_DESCRIPTION, SAMPLE_RESUME
from resume_analyzer.service import ResumeAnalyzer

logging.basicConfig(level=settings.log_level)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="AI Resume Analyzer API for ATS-style scoring and GenAI career assistance.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

analyzer = ResumeAnalyzer()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@app.get("/sample")
def sample() -> dict[str, str]:
    return {
        "resume_text": SAMPLE_RESUME,
        "job_description_text": SAMPLE_JOB_DESCRIPTION,
    }


@app.post("/analyze", response_model=AnalysisResponse)
def analyze(request: AnalysisRequest) -> AnalysisResponse:
    return analyzer.analyze(request)


def main() -> None:
    uvicorn.run(
        "resume_analyzer.api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )


if __name__ == "__main__":
    main()
