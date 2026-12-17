# ==========================================
# 1. BUILDER STAGE
# ==========================================
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ==========================================
# 2. TEST STAGE (Used by GitHub Actions PRs)
# ==========================================
FROM builder AS test

WORKDIR /app

COPY manage.py .
COPY accounts/ ./accounts
COPY chat/ ./chat
COPY config/ ./config
COPY static/ ./static

ENV APP_ENV=test \
    SECRET_KEY=ci-test-secret \
    DEBUG=False \
    DB_HOST=postgres \
    DB_NAME=ci_test_db \
    DB_USER=ci_user \
    DB_PASSWORD=ci_password \
    DB_PORT=5432 \
    DB_SSLMODE=disable

RUN python manage.py collectstatic --no-input

CMD ["python", "manage.py", "test"]

# ==========================================
# 3. PRODUCTION RUNTIME STAGE
# ==========================================
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=config.settings \
    PATH="/opt/venv/bin:$PATH"


WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/venv /opt/venv

COPY manage.py .
COPY entrypoint.sh .
COPY accounts/ ./accounts
COPY chat/ ./chat
COPY config/ ./config
COPY static/ ./static

RUN adduser --disabled-password --gecos "" appuser && \
    chmod +x /app/entrypoint.sh && \
    mkdir -p /app/staticfiles && \
    chown -R appuser:appuser /app

USER appuser

RUN APP_ENV=development SECRET_KEY=build-placeholder python manage.py collectstatic --no-input

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1/health/', timeout=3).read()"]

ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "--application-close-timeout", "30", "config.asgi:application"]
