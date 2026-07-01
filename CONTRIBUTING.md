# Contributing

## Development Setup

```bash
uv sync
uv run ruff check .
uv run pytest
PYTHONPATH=src uv run resume-analyzer-evaluate
PYTHONPATH=src uv run streamlit run frontend/app.py
```

## Pull Requests

- Keep changes focused.
- Add tests for behavior changes.
- Update docs when the user-facing workflow changes.
- Do not commit real API keys or private resume data.
