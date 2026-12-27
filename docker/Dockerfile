FROM python:3.12-slim

LABEL org.opencontainers.image.title="Longbox" \
      org.opencontainers.image.description="A lean, single-user, self-hosted comic and magazine server" \
      org.opencontainers.image.source="https://github.com/gmwestrup/longbox" \
      org.opencontainers.image.licenses="MIT"

# unrar-free gives rarfile a tool to read .cbr files (Longbox looks for it on PATH).
RUN apt-get update \
    && apt-get install -y --no-install-recommends unrar-free \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir "flask>=3.0" "pillow>=10.0" "rarfile>=4.1" "pymupdf>=1.24"

ENV LONGBOX_DOCKER=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY longbox.py .

EXPOSE 8767

HEALTHCHECK --interval=60s --timeout=5s --start-period=20s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8767/api/state', timeout=4)" || exit 1

CMD ["python", "longbox.py"]
