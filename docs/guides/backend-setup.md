# Backend setup

This project uses a separate Python + FastAPI backend because the server is responsible for AI and document-processing work, not just basic web CRUD. Python gives us the strongest ecosystem for ingestion, chunking, embeddings, retrieval, evaluation, and LLM workflows. Keeping this logic behind a dedicated API also keeps the frontend focused on the user experience while the backend owns data access, orchestration, and grounding.

## Init (from empty `backend/`)

```bash
cd backend
uv sync
uv add fastapi uvicorn pydantic pydantic-settings httpx structlog openai supabase pydantic-ai sqlalchemy alembic "psycopg[binary]" pgvector
uv add --dev pytest ruff
```

## Database migrations

Alembic owns database schema changes for this project. SQLAlchemy models describe the app tables, and Alembic migrations apply those changes to Supabase Postgres.

Initialize Alembic once from `backend/`:

```bash
uv run alembic init alembic
```

Configure `alembic/env.py` to import the app's SQLAlchemy metadata and read the direct database URL from `app.config.settings`. Use the direct/session Supabase database connection, not the transaction pooler URL, for migrations.

Create a migration after changing SQLAlchemy models:

```bash
uv run alembic revision --autogenerate -m "add document tables"
```

Always review the generated migration. Add explicit operations for Supabase/Postgres features that autogenerate cannot reliably infer:

- `create extension if not exists vector`
- `vector(1536)` columns
- generated `tsvector` columns
- HNSW and GIN indexes
- RLS enablement and policies

Apply migrations:

```bash
uv run alembic upgrade head
```

## Run

```bash
cd backend
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

## Chat request flow

![Backend chat request flow](../diagrams/backend-chat-flow.svg)

The token is checked once, at the top. After that every chat query runs with the user's own token, so RLS keeps each user to their own threads. The service-role key is used only to insert the `users` row, because `users` has no insert policy.

Endpoints (all require sign-in):

| Method | Path | What it does |
|---|---|---|
| `GET` | `/threads` | The user's threads, most recently active first |
| `POST` | `/threads` | Creates a thread titled "New chat" |
| `GET` | `/threads/{id}/messages` | Message history in the AI SDK's message shape |
| `POST` | `/chat/stream` | Streams the reply, then saves both messages |

`POST /chat/stream`, step by step:

1. The browser posts `{ id: threadId, messages: [...] }` with the Supabase bearer token.
2. `get_current_user` checks the token with Supabase Auth → `401` if missing, invalid or expired.
3. `ensure_user` inserts the `users` row if it doesn't exist yet.
4. The thread is loaded with the user's token → not found or someone else's → `404 Thread not found`.
5. Take the last user message; if the title is still "New chat", set it to the first ~60 characters. History comes from the database, not the browser.
6. Stream the reply: `start` → `text-start` → `text-delta` × n → `text-end` → `finish` → `[DONE]`.
7. After the stream ends, save the user and assistant messages with the next sequence numbers and bump the thread's `updated_at`.

If the user presses Stop (or closes the tab), the server cancels the stream and the words already sent are saved, so a reload shows what was on screen; if no words were sent, only the question is saved. The save runs in a shielded `anyio.CancelScope`, because otherwise the cancellation would abort it halfway. If saving fails, the stream ends with an `error` event instead of `finish`, so the client never shows a reply that vanishes on reload. If the user message's id is already stored (a regenerate), the old reply is replaced instead of saving the question twice. That only works when the client's message ids are UUIDs, so the frontend sets `generateId: () => crypto.randomUUID()` on `useChat`.

## Imports (`from app...`)

`backend/app` is installed as an editable package by `uv sync`, so `from app...` imports work from uvicorn, direct Python execution, tests, and Jupyter kernels that use the backend venv.

The `[build-system]` and `[tool.hatch.build.targets.wheel]` sections in `backend/pyproject.toml` tell uv how to install the local `app/` package. Without that package install, imports depend on the current working directory or a manually configured `PYTHONPATH`, which is fragile in notebooks and IDE run buttons.

Preferred API server command:

```bash
cd backend
uv run uvicorn app.main:app --reload
```

Direct file execution also works:

```bash
cd backend
uv run python app/main.py
```

For Jupyter, install and select the backend kernel:

```bash
cd backend
uv run python -m ipykernel install --user --name zorro-ai-copilot-backend --display-name "Zorro AI Copilot Backend"
```

Then notebooks can import backend modules:

```python
from app.config import settings
```

## Sample SEC data

From the repo root (stdlib-only script, no backend env needed):

```bash
uv run data/download.py
```
