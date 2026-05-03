FROM python:3.12-slim

WORKDIR /app

# Install system deps for Playwright + Chromium
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget \
    gnupg \
    ca-certificates \
    libxss1 \
    libnss3 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    libgbm1 \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml .
COPY src/ src/

# Install Python deps and Playwright with its bundled Chromium
RUN pip install --no-cache-dir -e ".[cli]" && \
    playwright install --with-deps chromium --no-shell

# Expose port Cloud Run requires
EXPOSE 8080

# Run the server with Streamable HTTP transport
CMD ["python", "-m", "mcp_web_crawler.server_http", "--port", "8080"]
