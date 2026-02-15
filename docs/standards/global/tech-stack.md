# Tech Stack

## Backend

- Python 3.12 with FastAPI + Uvicorn (ASGI)
- Pydantic v2 for data validation and DTOs
- dependency-injector for IoC (DeclarativeContainer)
- httpx for HTTP clients
- aws-lambda-powertools for tracing/logging

## Database

- PostgreSQL with psycopg2-binary (raw SQL composition, no ORM)

## Package Management & Build

- UV for dependency management
- Hatchling as build backend
- PoeThePoet for task automation

## Code Quality

- Ruff for linting and formatting (line max 120, double quotes, absolute imports)
- Bandit for security scanning
- pytest + pytest-cov for testing

## Infrastructure

- Docker (multi-stage, ARM64, python:3.12-slim)
- AWS ECS with CloudFormation
- GitHub Actions for CI/CD
- CEPSA JFrog Artifactory for private packages
