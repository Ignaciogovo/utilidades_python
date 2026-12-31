# extensiones-python:log_viewer
# __version__ = "1.0.3"
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

RUN apt-get update \
 && apt-get upgrade -y \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements.lock .
RUN pip install --no-cache-dir --require-hashes -r requirements.lock \
 && pip uninstall -y pip \
 && rm -rf /root/.cache/pip \
 && useradd --system --user-group --uid 10001 app
COPY --chown=app:app app.py log_reader.py ./
COPY --chown=app:app templates/ ./templates/
COPY --chown=app:app static/ ./static/
USER app
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=3)" || exit 1
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "app:app"]
