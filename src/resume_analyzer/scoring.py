from __future__ import annotations

import re

from resume_analyzer.models import (
    BulletRewrite,
    ExtractedJob,
    ExtractedResume,
    KeywordMatch,
    ScoreBreakdown,
    SkillGap,
)
from resume_analyzer.taxonomy import ACTION_VERBS, BUSINESS_KEYWORDS
from resume_analyzer.text_utils import clamp_score, contains_phrase


def score_resume(
    resume_text: str,
    job_text: str,
    resume: ExtractedResume,
    job: ExtractedJob,
) -> tuple[ScoreBreakdown, list[KeywordMatch], list[str], list[SkillGap], list[str]]:
    required_skills = job.required_skills
    preferred_skills = job.preferred_skills
    resume_skills = set(resume.skills)

    required_matches = [skill for skill in required_skills if skill in resume_skills]
    preferred_matches = [skill for skill in preferred_skills if skill in resume_skills]

    skills_score = _ratio_score(len(required_matches) + 0.5 * len(preferred_matches), len(required_skills) + 0.5 * len(preferred_skills))

    keyword_matches = build_keyword_matches(resume_text, job)
    missing_keywords = [match.keyword for match in keyword_matches if not match.found]
    keyword_score = _ratio_score(
        sum(match.found for match in keyword_matches),
        len(keyword_matches),
    )
    experience_score = score_experience(resume, job)
    education_score = score_education(resume, job)
    ats_score, ats_findings = score_ats_readability(resume_text, resume)
    overall = clamp_score(
        skills_score * 0.36
        + keyword_score * 0.24
        + experience_score * 0.18
        + education_score * 0.10
        + ats_score * 0.12
    )

    gaps = build_skill_gaps(required_skills, preferred_skills, resume_skills)
    return (
        ScoreBreakdown(
            skills=skills_score,
            keywords=keyword_score,
            experience=experience_score,
            education=education_score,
            ats_readability=ats_score,
            overall=overall,
        ),
        keyword_matches,
        missing_keywords,
        gaps,
        ats_findings,
    )


def build_strengths(
    resume: ExtractedResume,
    job: ExtractedJob,
    scores: ScoreBreakdown,
) -> list[str]:
    strengths: list[str] = []
    matched_required = [skill for skill in job.required_skills if skill in resume.skills]
    if matched_required:
        strengths.append(f"Matches key required skills: {', '.join(matched_required[:6])}.")
    if scores.experience >= 70:
        strengths.append("Experience signals align with the role expectations.")
    if resume.education:
        strengths.append("Education section is present and machine-readable.")
    if resume.email_found and resume.phone_found:
        strengths.append("Contact information appears ATS-readable.")
    if not strengths:
        strengths.append("Resume has enough text for a baseline match analysis.")
    return strengths[:5]


def build_weaknesses(scores: ScoreBreakdown, missing_keywords: list[str], gaps: list[SkillGap]) -> list[str]:
    weaknesses: list[str] = []
    if scores.skills < 70:
        weaknesses.append("Required skill coverage is below the recommended threshold.")
    if missing_keywords:
        weaknesses.append(f"Missing important job-description keywords: {', '.join(missing_keywords[:8])}.")
    high_priority_gaps = [gap.skill for gap in gaps if gap.priority == "high"]
    if high_priority_gaps:
        weaknesses.append(f"High-priority skill gaps: {', '.join(high_priority_gaps[:6])}.")
    if scores.ats_readability < 75:
        weaknesses.append("ATS readability can be improved with clearer formatting and measurable bullets.")
    if not weaknesses:
        weaknesses.append("No severe weaknesses detected in the deterministic analysis.")
    return weaknesses[:5]


def build_suggestions(
    scores: ScoreBreakdown,
    gaps: list[SkillGap],
    missing_keywords: list[str],
) -> list[str]:
    suggestions = [
        "Mirror the job title and top required skills in the resume summary when truthful.",
        "Rewrite bullets with action verb + scope + measurable outcome.",
    ]
    if gaps:
        suggestions.append(f"Add evidence for skill gaps: {', '.join(gap.skill for gap in gaps[:5])}.")
    if missing_keywords:
        suggestions.append(f"Use relevant missing keywords naturally: {', '.join(missing_keywords[:8])}.")
    if scores.education < 70:
        suggestions.append("Clarify education requirements by listing degree, institution, and relevant coursework.")
    return suggestions[:6]


def rewrite_bullets(resume: ExtractedResume, job: ExtractedJob) -> list[BulletRewrite]:
    source_bullets = resume.bullet_points[:4] or [
        "Worked on AI projects and documentation.",
        "Built applications using Python.",
    ]
    job_skills = job.required_skills[:4]
    rewrites: list[BulletRewrite] = []
    for bullet in source_bullets:
        skill_phrase = f" using {', '.join(job_skills[:2])}" if job_skills else ""
        rewritten = _ensure_action_verb(bullet)
        rewritten = f"{rewritten.rstrip('.')}{skill_phrase}, improving role alignment and business readability."
        rewrites.append(
            BulletRewrite(
                original=bullet,
                rewritten=rewritten,
                reason="Adds action-oriented phrasing, job keywords, and outcome language.",
            )
        )
    return rewrites


def build_cover_letter(resume: ExtractedResume, job: ExtractedJob, scores: ScoreBreakdown) -> str:
    candidate = resume.candidate_name or "Candidate"
    role = job.job_title or "the role"
    skills = ", ".join([skill for skill in job.required_skills if skill in resume.skills][:5])
    skills_sentence = (
        f"My background aligns with the role through {skills}." if skills else
        "My background aligns with the role through practical AI product development."
    )
    return (
        f"Dear Hiring Team,\n\n"
        f"I am excited to apply for {role}. {skills_sentence} "
        f"I have built deployed AI applications with testing, documentation, and evaluation, "
        f"and I approach GenAI work with both engineering discipline and business context.\n\n"
        f"Your job description emphasizes practical delivery, stakeholder value, and reliable AI workflows. "
        f"My resume currently scores {scores.overall}/100 against the role in this analyzer, and the main "
        f"areas I would emphasize are measurable project impact, relevant tooling, and clear communication.\n\n"
        f"Best regards,\n{candidate}"
    )


def build_interview_questions(resume: ExtractedResume, job: ExtractedJob, gaps: list[SkillGap]) -> list[str]:
    role = job.job_title or "this role"
    questions = [
        f"Walk me through a project that best prepares you for {role}.",
        "How would you evaluate whether a GenAI feature is working well for users?",
        "Describe a time you translated ambiguous requirements into a working technical solution.",
        "How would you design this resume analyzer for enterprise recruiters?",
    ]
    for gap in gaps[:3]:
        questions.append(f"How would you quickly ramp up on {gap.skill} for this role?")
    if "openai api" in job.required_skills:
        questions.append("How would you design prompts and structured outputs for reliable resume analysis?")
    return questions[:8]


def build_keyword_matches(resume_text: str, job: ExtractedJob) -> list[KeywordMatch]:
    matches: list[KeywordMatch] = []
    for skill in job.required_skills:
        matches.append(KeywordMatch(keyword=skill, found=contains_phrase(resume_text, skill), category="required_skill"))
    for skill in job.preferred_skills[:8]:
        matches.append(KeywordMatch(keyword=skill, found=contains_phrase(resume_text, skill), category="preferred_skill"))
    for keyword in job.keywords[:16]:
        if keyword not in {match.keyword for match in matches}:
            matches.append(KeywordMatch(keyword=keyword, found=contains_phrase(resume_text, keyword), category="keyword"))
    for keyword in BUSINESS_KEYWORDS:
        if contains_phrase(" ".join(job.keywords), keyword):
            matches.append(KeywordMatch(keyword=keyword, found=contains_phrase(resume_text, keyword), category="business"))
    return matches[:35]


def build_skill_gaps(
    required_skills: list[str],
    preferred_skills: list[str],
    resume_skills: set[str],
) -> list[SkillGap]:
    gaps: list[SkillGap] = []
    for skill in required_skills:
        if skill not in resume_skills:
            gaps.append(
                SkillGap(
                    skill=skill,
                    priority="high",
                    reason="Required skill appears in the job description but not in the resume.",
                )
            )
    for skill in preferred_skills:
        if skill not in resume_skills:
            gaps.append(
                SkillGap(
                    skill=skill,
                    priority="medium",
                    reason="Preferred skill could improve match strength.",
                )
            )
    return gaps[:10]


def score_experience(resume: ExtractedResume, job: ExtractedJob) -> int:
    if not job.experience_requirements:
        return 78 if resume.experience_keywords else 55
    required_years = _max_years(" ".join(job.experience_requirements))
    if required_years == 0:
        return 75
    return clamp_score((resume.experience_years / required_years) * 100)


def score_education(resume: ExtractedResume, job: ExtractedJob) -> int:
    if not job.education_requirements:
        return 85 if resume.education else 50
    if not resume.education:
        return 25
    education_text = " ".join(resume.education).lower()
    requirement_text = " ".join(job.education_requirements).lower()
    if "master" in requirement_text or "msc" in requirement_text:
        return 100 if ("master" in education_text or "msc" in education_text) else 65
    if "bachelor" in requirement_text:
        return 100 if any(term in education_text for term in ("bachelor", "master", "msc")) else 65
    return 80


def score_ats_readability(resume_text: str, resume: ExtractedResume) -> tuple[int, list[str]]:
    score = 100
    findings: list[str] = []
    if not resume.email_found:
        score -= 12
        findings.append("Email address was not detected.")
    if not resume.phone_found:
        score -= 10
        findings.append("Phone number was not detected.")
    if len(resume_text.split()) < 120:
        score -= 12
        findings.append("Resume appears short; add more accomplishment detail.")
    if not resume.bullet_points:
        score -= 14
        findings.append("No bullet points detected; ATS systems and recruiters prefer scan-friendly bullets.")
    bullet_text = " ".join(resume.bullet_points).lower()
    if resume.bullet_points and not any(verb in bullet_text for verb in ACTION_VERBS):
        score -= 10
        findings.append("Bullets could use stronger action verbs.")
    if not re_has_metric(resume_text):
        score -= 10
        findings.append("Few measurable outcomes detected; add numbers where truthful.")
    if not findings:
        findings.append("Resume is readable for baseline ATS parsing.")
    return clamp_score(score), findings


def _ratio_score(numerator: float, denominator: float) -> int:
    if denominator <= 0:
        return 75
    return clamp_score((numerator / denominator) * 100)


def _max_years(text: str) -> float:
    values = [float(match) for match in re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)", text, re.I)]
    return max(values) if values else 0.0


def re_has_metric(text: str) -> bool:
    return bool(re.search(r"\d+[%+$]?", text))


def _ensure_action_verb(bullet: str) -> str:
    lower = bullet.lower()
    if any(lower.startswith(verb) for verb in ACTION_VERBS):
        return bullet[0].upper() + bullet[1:]
    return f"Built {bullet[0].lower() + bullet[1:] if bullet else 'project work'}"
