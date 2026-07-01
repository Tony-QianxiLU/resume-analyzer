# Architecture

## System Overview

```mermaid
flowchart TD
    user["Job seeker / recruiter / career consultant"] --> streamlit["Streamlit product UI"]
    streamlit --> fastapi["FastAPI backend"]
    fastapi --> extraction["Extraction layer"]
    extraction --> scoring["ATS scoring engine"]
    scoring --> gaps["Skill gap and keyword matching"]
    gaps --> deterministic["Deterministic generation"]
    deterministic --> openai["Optional OpenAI structured enhancement"]
    openai --> response["Pydantic response model"]
    response --> streamlit
```

## Backend Components

| Component | Responsibility |
| --- | --- |
| `api.py` | FastAPI routes for health, sample data, and analysis. |
| `extractor.py` | Extracts resume profile and job profile signals. |
| `scoring.py` | Computes ATS-style scoring, keyword matching, skill gaps, suggestions, rewrites, cover letter draft, and interview questions. |
| `llm.py` | Optional OpenAI structured-output enhancement when an API key is configured. |
| `evaluation.py` | Offline benchmark suite for regression checks. |
| `document_loader.py` | TXT/PDF upload parsing for the Streamlit frontend. |

## Product Flow

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit
    participant A as FastAPI
    participant E as Extractor
    participant C as Scoring Engine
    participant L as Optional OpenAI

    U->>S: Upload resume and job description
    S->>A: POST /analyze
    A->>E: Extract resume and job profiles
    E->>C: Send structured signals
    C->>C: Score skills, keywords, experience, education, ATS readability
    C->>L: Optional structured enhancement
    L-->>C: Improved prose assets
    C-->>A: Structured AnalysisResponse
    A-->>S: JSON response
    S-->>U: Score, gaps, rewrites, cover letter, interview questions
```

## Design Decisions

- FastAPI and Streamlit are split so the analysis engine can become an API product, not only a demo UI.
- Deterministic analysis runs without an OpenAI key, which makes tests, CI, and public demos reliable.
- OpenAI enhancement is optional and uses structured output principles so the UI can trust the response shape.
- Scoring is explicit and explainable, which is important for recruiter and career-consulting workflows.
- Evaluation is included from v0.1.0 so future prompt, model, or scoring changes have a baseline.
