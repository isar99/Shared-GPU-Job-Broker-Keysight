# Stage 1: Build dependencies
FROM python:3.12-slim AS builder

WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Stage 2: Runtime image
FROM python:3.12-slim

RUN useradd --create-home --shell /bin/bash broker
WORKDIR /app

COPY --from=builder /install /usr/local
COPY app/ ./app/

RUN mkdir -p /data && chown -R broker:broker /data /app
USER broker

ENV FLASK_APP=app.app:create_app \
    DATABASE_URL=sqlite:////data/broker.db \
    BROKER_POLICY=isolated \
    IDLE_TIMEOUT_MINUTES=5

EXPOSE 5000

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/healthz')"

# Single worker ensures in-memory Clock stays synchronized with SQLite state
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "app.app:create_app()"]
