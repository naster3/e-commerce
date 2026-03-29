FROM python:3.11-slim

WORKDIR /app/sanity_services

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
COPY sanity_services/requirements.txt /app/sanity_services/requirements.txt
RUN pip install --no-cache-dir -r /app/sanity_services/requirements.txt

COPY shared /app/shared
COPY sanity_services /app/sanity_services

ENV PYTHONUNBUFFERED=1

EXPOSE 5001

CMD ["gunicorn", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:5001", "app:app"]
