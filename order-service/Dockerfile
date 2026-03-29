FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY shared /app/shared
COPY order-service /app/order-service

WORKDIR /app/order-service

EXPOSE 5002

ENV APP_HOST=0.0.0.0
ENV APP_PORT=5002

CMD ["gunicorn", "--bind", "0.0.0.0:5002", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "app:app"]
