# AI Resume Analyzer

[![CI](https://github.com/Tony-QianxiLU/resume-analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/Tony-QianxiLU/resume-analyzer/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Tony-QianxiLU/resume-analyzer)](https://github.com/Tony-QianxiLU/resume-analyzer/releases)
[![Live Demo](https://img.shields.io/badge/live-demo-ff4b4b)](https://tony-qianxilu-resume-analyzer.streamlit.app/)
[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/frontend-Streamlit-ff4b4b)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A production-minded AI Resume Analyzer for job seekers, recruiters, and career consultants. It compares a resume against a job description, produces ATS-style scoring, detects skill gaps, matches keywords, rewrites resume bullets, drafts a cover letter, and generates interview questions.

This project is designed as a practical AI product, not a toy LLM wrapper. It demonstrates business-facing GenAI product thinking: structured analysis, scoring logic, deterministic fallbacks, optional OpenAI enhancement, FastAPI backend, Streamlit frontend, evaluation, tests, CI, Docker, and interview-ready documentation.

Live demo: <https://tony-qianxilu-resume-analyzer.streamlit.app/>

## Features

- Upload or paste a resume.
- Upload or paste a job description.
- Extract candidate skills, education, experience signals, bullets, and contact readability.
- Extract job title, required skills, preferred skills, responsibilities, keywords, and education requirements.
- ATS-style scoring across skills, keywords, experience, education, and readability.
- Overall match score with weighted scoring.
- Skill gap detection with priority labels.
- Keyword matching and missing keyword list.
- Strengths, weaknesses, and improvement suggestions.
- Resume bullet rewrite suggestions.
- Cover letter draft.
- Interview questions tailored to the role.
- FastAPI backend with `/analyze`, `/sample`, and `/health`.
- Streamlit frontend with local in-process demo mode or FastAPI backend mode.
- Offline evaluation suite and generated reports.
- Docker and Docker Compose.

## Architecture

```mermaid
flowchart TD
    user["Job seeker / recruiter"] --> ui["Streamlit frontend"]
    ui --> api["FastAPI backend"]
    api --> extractor["Extraction layer"]
    extractor --> scorer["ATS scoring engine"]
    scorer --> gaps["Skill gap + keyword matching"]
    gaps --> generator["Deterministic generator"]
    generator --> llm["Optional OpenAI structured enhancement"]
    llm --> response["Structured analysis response"]
```

## Tech Stack

- Python 3.12
- FastAPI
- Streamlit
- OpenAI API
- pydantic
- pypdf
- pytest
- Ruff
- uv
- Docker
- GitHub Actions

## Quick Start

Install dependencies:

```bash
uv sync
```

Run the API:

```bash
PYTHONPATH=src uv run resume-analyzer-api
```

Run the Streamlit app:

```bash
PYTHONPATH=src uv run streamlit run frontend/app.py
```

Open a pre-populated demo view:

```text
http://localhost:8501/?demo=1
```

Run tests and evaluation:

```bash
uv run ruff check .
uv run pytest
PYTHONPATH=src uv run resume-analyzer-evaluate
```

## Environment Variables

Copy the example file:

```bash
cp .env.example .env
```

| Variable | Required | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | No | Enables optional OpenAI enhancement. |
| `OPENAI_MODEL` | No | Model used for optional structured output generation. |
| `RESUME_ANALYZER_API_URL` | No | Streamlit backend URL. |
| `LOG_LEVEL` | No | Backend logging level. |

The app works without an OpenAI key through deterministic scoring and generation.

## Screenshots

![AI Resume Analyzer screenshot](docs/images/resume-analyzer.png)

Mobile layout verification is included at `docs/images/resume-analyzer-mobile.png`.

## Demo GIF

![AI Resume Analyzer demo](docs/demo/resume-analyzer-demo.gif)

## Walkthrough Video

[Watch the 63-second project walkthrough](docs/video/resume-analyzer-walkthrough.mp4)

## Evaluation

The offline evaluation suite checks whether the analyzer detects expected skills, identifies expected gaps, reaches a score threshold, and produces suggestions and rewritten bullets.

Current target metrics:

| Metric | Target |
| --- | ---: |
| Skill detection rate | 100% |
| Gap detection rate | 100% |
| Score threshold rate | 100% |
| Suggestion coverage rate | 100% |

Run:

```bash
PYTHONPATH=src uv run resume-analyzer-evaluate
```

Reports:

- `reports/evaluation-report.md`
- `reports/evaluation-report.json`

## Product Design Notes

- ATS scoring is included because job seekers and recruiters care about structured fit, not only prose feedback.
- Deterministic scoring makes the app explainable, testable, and CI-friendly.
- Optional OpenAI enhancement improves language quality while preserving a reliable baseline.
- Structured response models make the UI predictable and reduce parsing risk.
- Evaluation creates a measurable baseline for future prompt, model, or scoring changes.

## Interview Preparation

See [docs/interview-prep.md](docs/interview-prep.md) for recruiter explanations, architecture questions, system design prompts, tradeoffs, STAR stories, and follow-up questions.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
