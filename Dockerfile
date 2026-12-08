FROM python:3.11-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --system --uid 10005 appuser

COPY requirements.txt requirements.txt 
RUN pip3 install --no-cache-dir -r requirements.txt \
    && pip3 uninstall -y setuptools wheel pip

COPY --chown=appuser:appuser . .

USER appuser

EXPOSE 8000
CMD [ "gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "app:app" ] 
