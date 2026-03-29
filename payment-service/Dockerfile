FROM python:3.11-slim

WORKDIR /app/payment-service

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc postgresql-client curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
COPY payment-service/requirements.txt /app/payment-service/requirements.txt

RUN pip install --upgrade pip \
    && pip install -r /app/payment-service/requirements.txt

COPY shared /app/shared
COPY payment-service /app/payment-service

RUN adduser --disabled-password --gecos '' appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 5002

HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5002/health', timeout=5)"

CMD ["gunicorn", "--bind", "0.0.0.0:5002", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--timeout", "120", "--log-level", "info", "app.app:app"]
