# Docs: https://docs.docker.com/reference/dockerfile/
FROM python:3.13.6-slim AS base

# Builder stage
# =============================================================================
# Create a builder stage based on the "base" image
FROM base AS builder
# Move to working directory /build
WORKDIR /build
# Install uv package manager
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
# Update the package list and install curl
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl
# Copy the entire source code into the container
COPY . .
# Install dependencies
RUN uv sync --no-managed-python \
    --frozen \
    --no-cache \
    --no-dev

# Production stage
# =============================================================================
# Create a production stage to run the App Hub Backend application
FROM base AS production
# Move to working directory /prod
WORKDIR /prod
# Copy curl from builder stage for healthcheck
COPY --from=builder /usr/bin/curl /usr/bin/curl
COPY --from=builder \
    /usr/lib/aarch64-linux-gnu/libbrotlicommon* \
    /usr/lib/aarch64-linux-gnu/libgssapi_krb5* \
    /usr/lib/aarch64-linux-gnu/libbrotlidec* \
    /usr/lib/aarch64-linux-gnu/libldap-2.5* \
    /usr/lib/aarch64-linux-gnu/libnghttp2* \
    /usr/lib/aarch64-linux-gnu/liblber-2.5* \
    /usr/lib/aarch64-linux-gnu/libk5crypto* \
    /usr/lib/aarch64-linux-gnu/libkeyutils* \
    /usr/lib/aarch64-linux-gnu/libsasl2* \
    /usr/lib/aarch64-linux-gnu/libcurl* \
    /usr/lib/aarch64-linux-gnu/librtmp* \
    /usr/lib/aarch64-linux-gnu/libssh2* \
    /usr/lib/aarch64-linux-gnu/libkrb5* \
    /usr/lib/aarch64-linux-gnu/libpsl* \
    /usr/lib/aarch64-linux-gnu/
# Copy source code from builder stage
COPY --from=builder /build/.env.prod /prod/.env.prod
COPY --from=builder /build/.venv /prod/.venv
COPY --from=builder /build/src /prod/src
# Set the environment variable
ENV PYTHONPATH=.
ENV NO_COLOR=1
ENV APP_MODE=prod
# Document the port that may need to be published
EXPOSE 8080
# Start the application
CMD [".venv/bin/python", "-OO", "-q", "-X", "no_debug_ranges", "src/main.py"]
