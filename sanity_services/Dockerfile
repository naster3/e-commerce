FROM python:3.11-slim

# Working directory for this service inside the monolith container layout.
WORKDIR /app/sanity_services

# System dependency needed by healthcheck.
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

# Install shared + service dependencies.
COPY requirements.txt /app/requirements.txt
COPY sanity_services/requirements.txt /app/sanity_services/requirements.txt
RUN pip install --no-cache-dir -r /app/sanity_services/requirements.txt

# Copy source code for shared libs and this service.
COPY shared /app/shared
COPY sanity_services /app/sanity_services

ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=app.py

EXPOSE 5001

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5001", "app:create_app()"]
