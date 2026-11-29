# Architecture

Memora is a small FastAPI service for storing and retrieving agent memories.

## Request flow

1. `app/main.py` creates the FastAPI application and mounts the versioned API.
2. `app/api/routes/memories.py` validates HTTP input and translates missing records to `404`.
3. `app/services/memory_service.py` implements memory operations using a SQLAlchemy session.
4. `app/models/memory.py` maps memories to the `memories` table.
5. `app/db/database.py` creates the engine and provides a per-request database session.

## Storage and configuration

SQLite is the default store at `data/memories.db`. Set `DATABASE_URL` to use another
SQLAlchemy-supported database. Settings are loaded from environment variables or
an optional root `.env` file. Tables are created during application startup.

Each memory has a UUID, text content, arbitrary JSON metadata, and creation/update
timestamps. The API supports create, get, update, delete, paginated listing, and
case-insensitive substring search over content.

## API

All memory endpoints are under `/api/v1/memories`. Interactive API documentation is
available at `/docs` when the service is running.
