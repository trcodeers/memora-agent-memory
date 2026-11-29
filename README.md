# Memora Agent Memory

A lightweight REST API for storing and retrieving agent memories, built with
FastAPI and SQLAlchemy.

## Requirements

- Python 3.11+

## Run locally

```bash
uv sync
cp .env.example .env
uv run uvicorn app.main:app --reload
```

By default, the service stores data in `data/memories.db`. The directory and
database are created automatically. Open <http://localhost:8000/docs> for
interactive API documentation.

## API overview

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/health` | Health check |
| `POST` | `/api/v1/memories` | Create a memory |
| `GET` | `/api/v1/memories` | List memories (`q`, `limit`, `offset`) |
| `GET` | `/api/v1/memories/{memory_id}` | Get a memory |
| `PATCH` | `/api/v1/memories/{memory_id}` | Update a memory |
| `DELETE` | `/api/v1/memories/{memory_id}` | Delete a memory |

See [`examples/requests.http`](examples/requests.http) for request examples and
[`docs/architecture.md`](docs/architecture.md) for the architecture overview.
