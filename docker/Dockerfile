# ---- stage 1: build dependencies ----
FROM python:3.11-slim AS builder

ENV PIP_DEFAULT_TIMEOUT=180 \
    PIP_RETRIES=10

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements-docker.txt .

# Use a venv so the second pip install sees CPU PyTorch and never pulls CUDA wheels.
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Separate cached layer so CPU PyTorch is only downloaded once.
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

RUN pip install --no-cache-dir -r requirements-docker.txt

# ---- stage 2: slim runtime ----
FROM python:3.11-slim

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY src/ ./src/

# Non-root user (security best practice)
RUN useradd -m studyos \
    && mkdir -p /app/data /app/mlruns /home/studyos/.cache/huggingface \
    && chown -R studyos:studyos /app /home/studyos/.cache
USER studyos

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    --start-period=10m \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

COPY --chmod=755 docker/entrypoint.sh /entrypoint.sh

CMD ["/entrypoint.sh"]

