# Memora – Long-Term Memory Runtime for AI Agents

**Status:** Personal project · In development

Memora is a memory layer for AI agents. Its goal is to help an agent retain useful user-specific facts across conversations, retrieve relevant evidence when answering questions, update facts when circumstances change, and respect explicit forget requests.

> This repository is an early, runnable foundation. The current version demonstrates deterministic memory storage and lifecycle operations. LLM-based extraction, agent tool-calling, semantic retrieval, and benchmark results are planned—not yet implemented.

## Why build this?

A long conversation history is not the same as reliable memory. It can be expensive to resend, difficult to search, and ambiguous when facts change. Memora explores a structured alternative:

- **Remember:** store a fact with its source and timestamp.
- **Recall:** retrieve active facts for a user.
- **Update:** supersede an older fact while preserving its history.
- **Forget:** delete a fact on request.
- **Verify:** retain provenance so a system can inspect where a fact came from.

## Current capabilities

- FastAPI application with health and memory endpoints.
- Pydantic request/response validation.
- SQLite persistence through SQLAlchemy.
- User-scoped memory records.
- Basic temporal lifecycle: a new fact with the same predicate supersedes the previous active fact.
- Provenance fields for source type and source reference.
- Example requests in `examples/`.

The current lifecycle rule is intentionally simple. Production conflict resolution will need richer logic for uncertainty, time ranges, multiple values, and user confirmation.

## Architecture

```mermaid
flowchart TD
    U[Client / AI Agent] --> API[FastAPI API]
    API --> S[Pydantic Schemas]
    S --> M[Memory Service]
    M --> R[SQLAlchemy Repository]
    R --> DB[(SQLite)]
    M --> API
    API --> U

    LLM[Future: LLM Extraction & Tool Selection] -. structured facts / tool calls .-> API
    EVAL[Future: Evaluation Harness] -. quality checks .-> M
```

### Design principle: LLM reasons, Python enforces

The planned agent will use an LLM to interpret language and propose structured operations. Python will validate inputs, enforce user isolation and permissions, apply lifecycle rules, and perform database operations. The LLM will never receive unrestricted SQL access or choose the authenticated user's identity.

## Quick start

Requires Python 3.11+ and `uv`.

```bash
uv sync
uv run uvicorn app.main:app --reload
```

Open:
- API docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

The SQLite database is created at `./data/memora.db` on first startup.

## Try it

### 1. Save a memory

```bash
curl -X POST http://127.0.0.1:8000/memories \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "demo-user",
    "predicate": "lives_in",
    "value": "Patna",
    "source_type": "conversation",
    "source_ref": "demo-conversation-001"
  }'
```

### 2. Change the fact

```bash
curl -X POST http://127.0.0.1:8000/memories \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "demo-user",
    "predicate": "lives_in",
    "value": "Bengaluru",
    "source_type": "conversation",
    "source_ref": "demo-conversation-002"
  }'
```

The previous active `lives_in` fact is marked as superseded, rather than silently overwritten.

### 3. Recall active memories

```bash
curl "http://127.0.0.1:8000/memories?user_id=demo-user"
```

### 4. Forget a memory

Use the `id` returned when a memory was created:

```bash
curl -X DELETE http://127.0.0.1:8000/memories/MEMORY_ID?user_id=demo-user
```

This starter deletes the selected record from SQLite. A production forget workflow must also remove derived copies from caches, vector indexes, summaries, logs where appropriate, and test that deleted information cannot be retrieved again.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/memories` | Create a memory; supersedes an active fact with the same predicate |
| GET | `/memories?user_id=...` | List active memories for a user |
| GET | `/memories/{memory_id}?user_id=...` | Fetch one memory owned by the user |
| DELETE | `/memories/{memory_id}?user_id=...` | Forget one memory |

**Security note:** `user_id` is included in this prototype to make the API easy to try locally. In a real deployment, derive it from authenticated identity (for example, a verified JWT), never from an LLM tool argument or an untrusted request body.

## Project structure

```text
memora-starter/
├── app/
│   ├── api/routes/memories.py
│   ├── core/config.py
│   ├── db/database.py
│   ├── models/memory.py
│   ├── schemas/memory.py
│   ├── services/memory_service.py
│   └── main.py
├── docs/architecture.md
├── examples/requests.http
├── data/.gitkeep
├── .env.example
├── .gitignore
└── pyproject.toml
```

## Development roadmap

### Phase 1 — Foundation (current)
- [x] FastAPI application and health endpoint
- [x] Pydantic schemas
- [x] SQLite persistence with SQLAlchemy
- [x] Create, list, fetch, and forget memory endpoints
- [x] Basic temporal supersession by predicate
- [x] Provenance fields

### Phase 2 — Reliable memory lifecycle
- [ ] Add explicit `valid_from`, `valid_until`, and supersession links
- [ ] Distinguish facts, preferences, goals, and episodic events
- [ ] Add uncertainty and confirmation states
- [ ] Add controlled predicate vocabulary and deterministic conflict policies
- [ ] Add authenticated user isolation

### Phase 3 — LLM integration and agent tools
- [ ] Add provider abstraction (start with Gemini)
- [ ] Extract candidate facts into strict Pydantic output
- [ ] Implement `search_memories`, `save_memory`, `update_memory`, and `forget_memory` tools
- [ ] Build a bounded Python orchestration loop
- [ ] Keep database writes and authorization under Python control

### Phase 4 — Retrieval quality
- [ ] Add keyword and structured retrieval
- [ ] Evaluate whether embeddings and hybrid retrieval are actually needed
- [ ] Add relevance ranking and evidence selection
- [ ] Add citations/provenance in agent responses

### Phase 5 — Evaluation and production readiness
- [ ] Build a reproducible evaluation dataset
- [ ] Measure extraction precision/recall, Recall@K, answer accuracy, stale-memory rate, and forgetting leakage
- [ ] Compare no-memory, full-history, basic-memory, and Memora approaches
- [ ] Measure latency and token cost
- [ ] Add tests, observability, Docker, and PostgreSQL support

## Evaluation philosophy

Do not publish benchmark numbers until they have been run and documented. Planned metrics include:

- **Extraction precision / recall:** were the right facts extracted?
- **Recall@K:** did retrieval return the needed evidence in the top K?
- **Temporal accuracy:** did the system prefer the current fact while retaining history?
- **Forgetting leakage:** can a deleted fact still be retrieved?
- **Latency and token cost:** what does memory add to each request?

Potential public benchmarks to investigate include LongMemEval, LoCoMo, and MemoryAgentBench. Any comparison should document dataset version, prompt, model, settings, and limitations.

## Current limitations

- No LLM or agent orchestration is connected yet.
- No authentication; `user_id` is a prototype parameter.
- Same-predicate replacement is a simple demo policy, not general conflict resolution.
- No vector database or semantic search.
- Forget currently removes the selected database row only.
- No benchmark claims are made.

## License

Add a license before accepting external contributions. Until then, all rights are reserved by the repository owner.
