from __future__ import annotations

import re

from resume_analyzer.models import ExtractedJob, ExtractedResume
from resume_analyzer.taxonomy import CANONICAL_SKILLS, EDUCATION_TERMS
from resume_analyzer.text_utils import contains_phrase, extract_keywords, split_lines


TITLE_HINTS = [
    "engineer",
    "developer",
    "analyst",
    "consultant",
    "manager",
    "scientist",
    "intern",
    "architect",
    "specialist",
]


def extract_resume(text: str, candidate_name: str | None = None) -> ExtractedResume:
    lines = split_lines(text)
    skills = detect_skills(text)
    bullet_points = extract_bullet_points(lines)

    return ExtractedResume(
        candidate_name=candidate_name or infer_candidate_name(lines),
        current_title=infer_title(lines),
        email_found=bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)),
        phone_found=bool(re.search(r"(\+\d{1,3}[-.\s]?)?\(?\d{3,4}\)?[-.\s]?\d{3}[-.\s]?\d{3,4}", text)),
        skills=skills,
        experience_years=infer_years_experience(text),
        experience_keywords=extract_keywords(text, limit=20),
        education=extract_education(lines),
        certifications=extract_certifications(lines),
        bullet_points=bullet_points[:8],
    )


def extract_job(text: str, target_role: str | None = None) -> ExtractedJob:
    lines = split_lines(text)
    required = extract_skills_near_marker(text, "required")
    preferred = extract_skills_near_marker(text, "preferred")
    all_skills = detect_skills(text)
    required_skills = required or all_skills[:10]
    preferred_skills = [skill for skill in (preferred or all_skills) if skill not in required_skills]

    return ExtractedJob(
        job_title=target_role or infer_job_title(lines),
        required_skills=required_skills,
        preferred_skills=preferred_skills[:8],
        responsibilities=extract_section_items(lines, ("responsibilities", "what you will do")),
        experience_requirements=extract_experience_requirements(lines),
        education_requirements=extract_education_requirements(lines),
        keywords=extract_keywords(text, limit=35),
    )


def detect_skills(text: str) -> list[str]:
    found: list[str] = []
    for canonical, aliases in CANONICAL_SKILLS.items():
        if any(contains_phrase(text, alias) for alias in aliases):
            found.append(canonical)
    return found


def infer_candidate_name(lines: list[str]) -> str | None:
    for line in lines[:5]:
        if len(line.split()) in {2, 3} and not any(char.isdigit() for char in line):
            if not any(hint in line.lower() for hint in TITLE_HINTS):
                return line
    return None


def infer_title(lines: list[str]) -> str | None:
    for line in lines[:10]:
        lower = line.lower()
        if any(hint in lower for hint in TITLE_HINTS):
            return line[:120]
    return None


def infer_job_title(lines: list[str]) -> str | None:
    for line in lines[:8]:
        lower = line.lower()
        if any(hint in lower for hint in TITLE_HINTS):
            return line[:120]
    return lines[0][:120] if lines else None


def infer_years_experience(text: str) -> float:
    matches = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)", text, flags=re.IGNORECASE)
    values = [float(match) for match in matches]
    return max(values) if values else 0.0


def extract_education(lines: list[str]) -> list[str]:
    education_lines = []
    for line in lines:
        lower = line.lower()
        if any(term in lower for term in EDUCATION_TERMS):
            education_lines.append(line)
    return education_lines[:6]


def extract_certifications(lines: list[str]) -> list[str]:
    certs = []
    for line in lines:
        lower = line.lower()
        if "certified" in lower or "certification" in lower or re.search(r"\baws\b|\bazure\b", lower):
            certs.append(line)
    return certs[:6]


def extract_bullet_points(lines: list[str]) -> list[str]:
    bullets = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(("-", "*", "•")):
            bullets.append(stripped.lstrip("-*• ").strip())
    return bullets


def extract_section_items(lines: list[str], markers: tuple[str, ...]) -> list[str]:
    items: list[str] = []
    collecting = False
    for line in lines:
        lower = line.lower().rstrip(":")
        if any(marker in lower for marker in markers):
            collecting = True
            continue
        if collecting and re.match(r"^[A-Z][A-Za-z ]{2,25}:?$", line) and not line.startswith("-"):
            break
        if collecting and (line.startswith(("-", "*", "•")) or len(line.split()) > 4):
            items.append(line.lstrip("-*• ").strip())
    return items[:8]


def extract_skills_near_marker(text: str, marker: str) -> list[str]:
    pattern = re.compile(rf"{marker}\s+skills?(.+?)(?:\n\n|preferred|responsibilities|education|$)", re.I | re.S)
    match = pattern.search(text)
    if not match:
        return []
    return detect_skills(match.group(1))


def extract_experience_requirements(lines: list[str]) -> list[str]:
    return [line for line in lines if re.search(r"\d+\+?\s*(years|yrs)", line, re.I)][:5]


def extract_education_requirements(lines: list[str]) -> list[str]:
    return [
        line
        for line in lines
        if any(term in line.lower() for term in EDUCATION_TERMS)
        and ("required" in line.lower() or "degree" in line.lower())
    ][:5]
