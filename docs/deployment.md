# Deployment

## Local Development

Run the backend:

```bash
PYTHONPATH=src uv run resume-analyzer-api
```

Run the frontend:

```bash
PYTHONPATH=src uv run streamlit run frontend/app.py
```

## Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

Services:

- API: http://localhost:8000
- Frontend: http://localhost:8501

## Streamlit Cloud

The frontend can be deployed independently on Streamlit Cloud because it supports in-process demo mode.

Suggested settings:

- Repository: `Tony-QianxiLU/resume-analyzer`
- Branch: `main`
- Main file path: `frontend/app.py`
- Python version: `3.12`

Optional secrets:

```toml
OPENAI_API_KEY = "..."
OPENAI_MODEL = "gpt-5.5"
RESUME_ANALYZER_API_URL = "https://your-api.example.com"
```

## Backend Hosting Options

- Render
- Azure App Service
- Fly.io
- Railway
- Docker-compatible internal platform

The API is stateless, so it can be horizontally scaled behind a load balancer.
