# Dockerfile for Frontier Insurance Claims Processing Hosted Agent
# Builds a container compatible with Azure AI Foundry Hosted Agents
# 
# Build: docker build -t frontier-claims:latest .
# Run locally: docker run -p 8088:8088 --env-file .env frontier-claims:latest
# Deploy: azd up (builds in Azure Container Registry automatically)

# ============================================================================
# Base Image - Python 3.11 on Debian slim
# ============================================================================
# Using Python 3.11 for compatibility with agent-framework
# (Python 3.13 support is still experimental for some Azure SDKs)
FROM python:3.11-slim-bookworm AS base

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# ============================================================================
# Dependencies Layer (cached separately for faster rebuilds)
# ============================================================================
FROM base AS dependencies

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ============================================================================
# Application Layer
# ============================================================================
FROM base AS application

# Copy installed packages from dependencies layer
COPY --from=dependencies /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=dependencies /usr/local/bin /usr/local/bin

# Create directories for data and output
RUN mkdir -p /app/data /app/output

# Copy application code
COPY workflow_claims_hosted.py .

# Copy models from parent directory structure
# NOTE: In your actual deployment, you'll need to copy the models.py file
# Option 1: Copy from parent directory during build context
# Option 2: Include models.py in the hosted_agents/claims directory
COPY ../../frontier_insurance/models.py ./models.py

# Copy sample data files (optional - for testing)
# These will be overridden by mounted volumes or environment variables in production
# Note: Wildcard copy requires data directory to exist
COPY ../../frontier_insurance/data/ /app/data/

# ============================================================================
# Runtime Configuration
# ============================================================================

# Expose port 8088 (Azure AI Foundry hosting adapter default)
EXPOSE 8088

# Health check endpoint
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8088/health || exit 1

# Set non-root user for security
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app
USER appuser

# ============================================================================
# Entry Point
# ============================================================================

# Default command - starts the hosting adapter HTTP server
# This runs the workflow as an Azure AI Foundry hosted agent
# The hosting adapter:
#   - Listens on localhost:8088
#   - Exposes /responses endpoint (Responses API v1)
#   - Provides /health endpoint for health checks
#   - Enables OpenTelemetry tracing to Application Insights
CMD ["python", "workflow_claims_hosted.py"]

# ============================================================================
# Build Instructions
# ============================================================================
# 
# Local build (Windows ARM64 - for testing only):
#   docker build -t frontier-claims:latest .
#   docker run -p 8088:8088 --env-file .env frontier-claims:latest
# 
# Azure deployment (RECOMMENDED - builds in cloud as linux/amd64):
#   azd ai agent init -m agent.yaml
#   azd up
# 
# The azd CLI will:
#   1. Build this Dockerfile in Azure Container Registry (linux/amd64)
#   2. Push to your ACR
#   3. Deploy to Azure AI Foundry as a hosted agent
#   4. Configure managed identity, environment variables, and scaling
# 
# No local Docker required for deployment! ✅
