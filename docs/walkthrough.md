# Demo Walkthrough

## 60-90 Second Script

1. "This is an AI Resume Analyzer for job seekers, recruiters, and career consultants."
2. "The product compares a resume against a job description and returns an ATS-style match score, skill gaps, keyword matches, strengths, weaknesses, and improvement suggestions."
3. "The architecture is FastAPI backend plus Streamlit frontend. The backend owns extraction, scoring, generation, optional OpenAI enhancement, and evaluation."
4. "The app works without an API key through deterministic scoring, which keeps demos and CI reliable. With an OpenAI key, it can enhance rewrites, cover letters, and interview questions using structured outputs."
5. "The key interview value is that this is not just a model call. It has scoring logic, product workflow, explainable matching, tests, Docker, CI, and evaluation reports."
6. "The next production step would be authenticated user accounts, persistent analyses, recruiter dashboards, and calibrated evaluation with anonymized real resumes."

## Suggested Demo

1. Open the Streamlit frontend.
2. Use the sample resume and job description.
3. Click `Analyze Resume`.
4. Show the overall score and score breakdown.
5. Open `Skill Gaps` and explain missing keywords.
6. Open `Rewrite`, `Cover Letter`, and `Interview Prep`.
7. Mention FastAPI, Docker, CI, and evaluation.

## Video Asset

[Watch the 63-second walkthrough video](video/resume-analyzer-walkthrough.mp4)
