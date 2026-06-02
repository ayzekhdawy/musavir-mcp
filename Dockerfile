FROM python:3.12-slim

LABEL maintainer="İshak Hedeoğlu <ishakhedevi@gmail.com>"
LABEL description="Mali Müşavir MCP Server - Türkiye Mali Müşavirlik Araçları"

WORKDIR /app

# Sistem bağımlılıkları
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Python bağımlılıkları
COPY pyproject.toml .
RUN pip install --no-cache-dir ".[production]"

# Uygulama dosyaları
COPY . .

# Railway PORT environment variable
ENV PORT=8080

# Portu aç
EXPOSE 8080

# Sağlık kontrolü
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1

# Sunucuyu SSE modunda başlat
CMD ["python", "server.py"]