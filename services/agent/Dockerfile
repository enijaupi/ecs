# Agent service — Anthropic SDK + gRPC. Pure Python, no native deps beyond grpcio.

FROM python:3.12-slim AS base

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv==0.11.*

WORKDIR /app

COPY pyproject.toml ./
COPY uv.loc[k] ./
RUN uv sync --no-dev --frozen 2>/dev/null || uv sync --no-dev

COPY src/ ./src/

ENV PYTHONPATH=/app/src \
    PYTHONUNBUFFERED=1 \
    AGENT_PORT=50051

EXPOSE 50051

CMD ["uv", "run", "python", "-m", "agent.api"]
