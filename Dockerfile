# ---build---
FROM python:3.12.16-slim-bookworm AS builder

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt requirements.txt 
RUN pip3 install --no-cache-dir -r requirements.txt \
    && pip3 uninstall -y setuptools wheel pip

# ---runtime---
FROM python:3.12.16-slim-bookworm AS runtime 

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    WEB_CONCURRENCY=2

WORKDIR /app

RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --system --uid 10005 appuser \
    && pip3 uninstall -y setuptools wheel pip

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY . .

USER appuser

EXPOSE 8000
CMD [ "gunicorn", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "app:app" ] 
