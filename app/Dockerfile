FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.9.24 /uv /uvx /bin/

# Set the working directory
WORKDIR /app

# Switch to a domestic mirror and install system dependencies
# Install nodejs and npm if you need npx 
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources && \
    apt-get update && apt-get install -y \
    curl \
    supervisor \
    procps \
    vim \
    && rm -rf /var/lib/apt/lists/*

# Copy the dependency files and install the Python dependencies (the index is pinned in pyproject.toml)
COPY pyproject.toml uv.lock ./
# --frozen: do not re-resolve dependencies at build time, so the build matches uv.lock exactly
RUN uv sync --frozen

# Copy the application code
COPY app.py .
COPY config/ ./config/
COPY images/ ./images/
COPY mcp/ ./mcp/
COPY prompts/ ./prompts/
COPY space/ ./space/
COPY tools/ ./tools/
COPY utils/ ./utils/

# Copy the supervisor configuration file
COPY docker.conf /etc/supervisor/conf.d/supervisord.conf

# Set the entrypoint
ENTRYPOINT ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
