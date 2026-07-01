from __future__ import annotations

import json
import logging
from typing import Any

from openai import OpenAI

from resume_analyzer.config import settings
from resume_analyzer.models import AnalysisResponse, BulletRewrite

logger = logging.getLogger(__name__)


ENHANCEMENT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "strengths": {"type": "array", "items": {"type": "string"}},
        "weaknesses": {"type": "array", "items": {"type": "string"}},
        "improvement_suggestions": {"type": "array", "items": {"type": "string"}},
        "rewritten_bullets": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "original": {"type": "string"},
                    "rewritten": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["original", "rewritten", "reason"],
                "additionalProperties": False,
            },
        },
        "cover_letter_draft": {"type": "string"},
        "interview_questions": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "strengths",
        "weaknesses",
        "improvement_suggestions",
        "rewritten_bullets",
        "cover_letter_draft",
        "interview_questions",
    ],
    "additionalProperties": False,
}


def enhance_with_openai(response: AnalysisResponse, resume_text: str, job_text: str) -> AnalysisResponse:
    if not settings.openai_api_key:
        return response

    try:
        client = OpenAI(api_key=settings.openai_api_key)
        result = client.responses.create(
            model=settings.openai_model,
            input=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior recruiter and AI career coach. Improve the resume analysis "
                        "using the provided deterministic scoring. Be specific, business-oriented, "
                        "and truthful. Do not invent experience."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "resume_text": resume_text[:8000],
                            "job_description": job_text[:8000],
                            "deterministic_analysis": response.model_dump(),
                        }
                    ),
                },
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "resume_analysis_enhancements",
                    "schema": ENHANCEMENT_SCHEMA,
                    "strict": True,
                }
            },
        )
        payload = json.loads(result.output_text)
    except Exception as error:  # pragma: no cover - network/provider dependent
        logger.warning("OpenAI enhancement failed; using deterministic fallback: %s", error)
        return response

    response.strengths = payload["strengths"][:6]
    response.weaknesses = payload["weaknesses"][:6]
    response.improvement_suggestions = payload["improvement_suggestions"][:8]
    response.rewritten_bullets = [
        BulletRewrite(**item) for item in payload["rewritten_bullets"][:5]
    ]
    response.cover_letter_draft = payload["cover_letter_draft"]
    response.interview_questions = payload["interview_questions"][:10]
    response.metadata.llm_used = True
    response.metadata.model = settings.openai_model
    response.metadata.deterministic_fallback = False
    return response
