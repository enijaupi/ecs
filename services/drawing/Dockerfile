# Drawing service — ezdxf + build123d (OCCT) + gRPC.
#
# build123d ships OCP wheels for Linux x86_64, so pip install should work
# without building OCCT from source. If wheels are ever missing for your
# target platform, fall back to a conda-forge / micromamba base image.

FROM python:3.12-slim AS base

# System deps for OCP / build123d runtime.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      libgl1 \
      libglu1-mesa \
      libxrender1 \
      libxext6 \
      libsm6 \
      ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# uv for fast dep management.
RUN pip install --no-cache-dir uv==0.11.*

WORKDIR /app

# Dependency resolution — copy lockfile first for cache-friendliness.
COPY pyproject.toml ./
# uv.lock is generated on first `uv sync`; copy if it exists.
COPY uv.loc[k] ./
RUN uv sync --no-dev --frozen 2>/dev/null || uv sync --no-dev

# Source.
COPY src/ ./src/

ENV PYTHONPATH=/app/src \
    PYTHONUNBUFFERED=1 \
    DRAWING_PORT=50052

EXPOSE 50052

CMD ["uv", "run", "python", "-m", "drawing.api"]
