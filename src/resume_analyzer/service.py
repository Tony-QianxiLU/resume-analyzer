from __future__ import annotations

import logging

from resume_analyzer import __version__
from resume_analyzer.config import settings
from resume_analyzer.extractor import extract_job, extract_resume
from resume_analyzer.llm import enhance_with_openai
from resume_analyzer.models import AnalysisMetadata, AnalysisRequest, AnalysisResponse
from resume_analyzer.scoring import (
    build_cover_letter,
    build_interview_questions,
    build_strengths,
    build_suggestions,
    build_weaknesses,
    rewrite_bullets,
    score_resume,
)
from resume_analyzer.text_utils import normalize_text

logger = logging.getLogger(__name__)


class ResumeAnalyzer:
    def analyze(self, request: AnalysisRequest) -> AnalysisResponse:
        resume_text = normalize_text(request.resume_text)
        job_text = normalize_text(request.job_description_text)
        logger.info("Running resume analysis")

        resume = extract_resume(resume_text, request.candidate_name)
        job = extract_job(job_text, request.target_role)
        scores, keyword_matches, missing_keywords, skill_gaps, ats_findings = score_resume(
            resume_text,
            job_text,
            resume,
            job,
        )
        strengths = build_strengths(resume, job, scores)
        weaknesses = build_weaknesses(scores, missing_keywords, skill_gaps)
        suggestions = build_suggestions(scores, skill_gaps, missing_keywords)
        bullets = rewrite_bullets(resume, job)
        cover_letter = build_cover_letter(resume, job, scores)
        questions = build_interview_questions(resume, job, skill_gaps)

        response = AnalysisResponse(
            extracted_resume=resume,
            extracted_job=job,
            scores=scores,
            keyword_matches=keyword_matches,
            missing_keywords=missing_keywords[:15],
            skill_gaps=skill_gaps,
            strengths=strengths,
            weaknesses=weaknesses,
            improvement_suggestions=suggestions,
            rewritten_bullets=bullets,
            cover_letter_draft=cover_letter,
            interview_questions=questions,
            ats_findings=ats_findings,
            metadata=AnalysisMetadata(
                analyzer_version=__version__,
                llm_used=False,
                model=settings.openai_model if settings.openai_api_key else None,
                deterministic_fallback=True,
            ),
        )
        return enhance_with_openai(response, resume_text, job_text)
