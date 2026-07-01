FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock README.md ./
COPY src ./src
COPY frontend ./frontend

RUN uv sync --frozen --no-dev

EXPOSE 8000

CMD ["uv", "run", "resume-analyzer-api"]
