# Backend

FastAPI service for Zorro AI Copilot. Run every command from `backend/`.

## Setup

```sh
uv sync                  # create .venv and install deps (incl. dev)
cp .env.example .env     # then fill in real values
```

The app refuses to start if a required variable in `.env` is missing.

## Run

```sh
uv run uvicorn app.main:app --reload
```

Serves on http://127.0.0.1:8000 and restarts when you save a file. Add flags as needed, e.g. `--port 8001`. In production, drop `--reload` and bind to all interfaces: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Check it with `curl localhost:8000/health`; interactive API docs are at http://127.0.0.1:8000/docs.

If you get `Address already in use`, another copy is running:

```sh
lsof -ti :8000 | xargs kill
```

## Dependencies

```sh
uv add <package>         # runtime dep (read the policy in ../AGENTS.md first)
uv add --dev <package>   # dev-only dep
uv remove <package>
```

## Interactive exploration

Select lines in a file and press Shift+Enter to run them in the Jupyter Interactive Window. Pick the `backend/.venv/bin/python` kernel — the system Python lacks the deps and fails with `ModuleNotFoundError`.

Secrets in `settings` print as `**********`; read one with `settings.openai_api_key.get_secret_value()`.

## Lint and test

```sh
uv run ruff check .
uv run ruff format .
uv run pytest
```
