FROM python:3.11-slim

ENV PIP_DEFAULT_TIMEOUT=600 \
    PIP_RETRIES=10

RUN pip install --no-cache-dir mlflow==3.19.0 \
    && useradd --create-home --uid 1000 mlflow \
    && mkdir -p /mlflow \
    && chown -R mlflow:mlflow /mlflow

WORKDIR /mlflow
USER mlflow

EXPOSE 5000

CMD ["mlflow", "server", "--host", "0.0.0.0", "--port", "5000", "--backend-store-uri", "sqlite:///mlflow.db", "--default-artifact-root", "/mlflow/mlruns"]
