from __future__ import annotations

from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    resume_text: str = Field(..., min_length=20)
    job_description_text: str = Field(..., min_length=20)
    candidate_name: str | None = None
    target_role: str | None = None


class ExtractedResume(BaseModel):
    candidate_name: str | None = None
    current_title: str | None = None
    email_found: bool = False
    phone_found: bool = False
    skills: list[str] = Field(default_factory=list)
    experience_years: float = 0.0
    experience_keywords: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    bullet_points: list[str] = Field(default_factory=list)


class ExtractedJob(BaseModel):
    job_title: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    experience_requirements: list[str] = Field(default_factory=list)
    education_requirements: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)


class ScoreBreakdown(BaseModel):
    skills: int
    keywords: int
    experience: int
    education: int
    ats_readability: int
    overall: int


class KeywordMatch(BaseModel):
    keyword: str
    found: bool
    category: str


class SkillGap(BaseModel):
    skill: str
    priority: str
    reason: str


class BulletRewrite(BaseModel):
    original: str
    rewritten: str
    reason: str


class AnalysisMetadata(BaseModel):
    analyzer_version: str
    llm_used: bool
    model: str | None = None
    deterministic_fallback: bool = True


class AnalysisResponse(BaseModel):
    extracted_resume: ExtractedResume
    extracted_job: ExtractedJob
    scores: ScoreBreakdown
    keyword_matches: list[KeywordMatch]
    missing_keywords: list[str]
    skill_gaps: list[SkillGap]
    strengths: list[str]
    weaknesses: list[str]
    improvement_suggestions: list[str]
    rewritten_bullets: list[BulletRewrite]
    cover_letter_draft: str
    interview_questions: list[str]
    ats_findings: list[str]
    metadata: AnalysisMetadata
