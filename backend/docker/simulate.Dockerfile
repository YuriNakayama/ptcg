# Local cabt match runner image (linux/amd64).
#
# The native `cg` engine bundled with kaggle-environments is Linux x86-64 only,
# so cabt matches cannot run on macOS / Apple Silicon hosts directly. This image
# pins linux/amd64 so the engine's libcg.so loads, installs the backend deps, and
# runs `python -m simulate`.
#
# Build context is the repo root:
#   docker build --platform=linux/amd64 -t ptcg-simulate -f backend/docker/simulate.Dockerfile .
#
# Run (mount the repo so edits to pipeline/ are picked up without rebuild):
#   docker run --rm --platform=linux/amd64 -v "$PWD:/work" -w /work/backend \
#     ptcg-simulate python -m simulate match rulebase/case1 rulebase/case2 -n 10

FROM --platform=linux/amd64 python:3.13-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    UV_CACHE_DIR=/root/.cache/uv \
    UV_PROJECT_ENVIRONMENT=/opt/venv

# build-essential: some wheels build native extensions; libgomp1: cg runtime dep.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    curl \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

RUN curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin sh

# Install deps into a baked venv. Only the lockfiles invalidate this layer.
WORKDIR /opt/ptcg
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-install-project --no-dev

# Put the baked venv on PATH; the mounted repo provides the source at runtime.
# The competition `cg` engine (with api.py + libcg.so) is vendored under
# backend/docker/vendor and added to PYTHONPATH so agents can `import cg.api`,
# mirroring how `cg/` is bundled into the Kaggle submission tar.gz.
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONPATH=/work/backend/src:/work/backend:/work/backend/docker/vendor

WORKDIR /work/backend
ENTRYPOINT []
CMD ["python", "-m", "simulate", "--help"]
