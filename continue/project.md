
# Project Rules

You are working with a Python Backend project.

## Technology Stack
- Python 3.13
- FastAPI
- PostgreSQL
- SQLAlchemy 2.0
- AsyncSession
- Alembic
- Redis
- Docker
- Pytest

## Architecture
The project uses layered architecture:

- routers: HTTP endpoints
- services: business logic
- repositories: database operations
- models: SQLAlchemy models
- schemas: Pydantic schemas
- core: configuration, security, database

## Coding Rules
- Use async/await for database operations.
- Use SQLAlchemy 2.0 syntax.
- Use dependency injection in FastAPI.
- Keep business logic out of routers.
- Keep database queries inside repositories.
- Follow existing project conventions.
- Do not unnecessarily change project structure.
- Before modifying code, inspect related files.
- Explain which files will be changed and why.
- Do not rewrite existing code without a reason.
