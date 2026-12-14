# Stage 1: build di Angular
FROM oven/bun:latest AS frontend-builder
WORKDIR /frontend
ARG APP_VERSION=0.0.0-dev

COPY frontend/package*.json ./
COPY frontend/bun.lock ./
RUN bun install --frozen-lockfile
COPY frontend/ ./

# crea in modo dinamico la versione dell'app
# e la scrive nel file src/app/core/constants/version.ts
RUN echo "export const APP_VERSION = '$APP_VERSION';" > src/app/core/version.ts

RUN bun run build


# Stage 2: backend FastAPI + file statici
FROM ghcr.io/astral-sh/uv:alpine
RUN apk add --no-cache openssl
WORKDIR /app
ARG API_VERSION=0.0.0-dev

COPY backend/uv.lock ./
COPY backend/pyproject.toml ./
COPY backend/.python-version ./
RUN uv sync  --frozen
COPY backend/ ./

COPY --from=frontend-builder /frontend/dist/ca/browser /app/browser

# crea in modo dinamico la versione dell'app
# e la scrive nel file src/app/core/constants/version.ts
RUN echo "API_VERSION = '$API_VERSION'" > app/core/version.py

ENV SECURITY_TOKEN=NOT_SET
ENV MODE=production

VOLUME ["/app/PKI"]
EXPOSE 8000
CMD ["uv",  "run", "fastapi", "run", "app/main.py", "--proxy-headers", "--port", "8000"]


# USAGE
# Build the Docker image
# docker build -t cert-auth:latest .

# Run the Docker container
# docker run -p 8000:8000 -v ./PKI:/app/PKI --env MODE=PRODUCTION --env SECURITY_TOKEN="ciaiciaicaiciaicia" cert-auth:latest
