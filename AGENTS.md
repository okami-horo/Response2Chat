# Repository Guidelines

## Project Structure & Module Organization

- `main.py` — FastAPI app + core protocol mapping (Chat Completions ⇄ Responses), upstream proxying, and stream/non-stream handling.
- `tests/` — `unittest` suite (start with `tests/test_convert_chat_to_response_request.py`).
- Config: `.env.example` is the template; `.env` is local/deploy config and must not be committed (already ignored by `.gitignore`).
- Container: `Dockerfile`, `docker-compose.yml`.
- Windows helper: `start.bat`.

## Build, Test, and Development Commands

- Python: 3.11+ recommended (Docker base image is 3.11). Optional venv: `python -m venv .venv`
- Install deps: `pip install -r requirements.txt`
- Configure: `cp .env.example .env` and set `RESPONSE_API_BASE=https://.../v1`
- Run (dev): `uvicorn main:app --host 0.0.0.0 --port 8000 --reload`
- Run (simple): `python main.py`
- Smoke test: `curl http://localhost:8000/health` (API docs: `http://localhost:8000/docs`)
- Docker: `docker-compose up -d --build` (or `docker compose up -d --build`)
- Tests: `python -m unittest discover -s tests -v`

## Coding Style & Naming Conventions

- Python: 4-space indentation, keep functions single-purpose, prefer type hints when touching request/response shapes.
- Naming: `PascalCase` for Pydantic models, `snake_case` for functions/vars, `UPPER_SNAKE_CASE` for env/constants.
- Logging: do not log `Authorization` values, tokens, or full user payloads; redact before printing.
- If the project grows beyond one file, add a package like `response2chat/` and keep `main.py` as the entrypoint to preserve existing run/Docker commands.

## Testing Guidelines

- Framework: stdlib `unittest`.
- Naming: `tests/test_*.py`, classes `Test*`, methods `test_*`.
- Add/adjust tests for every mapping change (roles, `tool_calls`, content item types, streaming).

## Commit & Pull Request Guidelines

- Git history mixes Chinese/English and sometimes follows Conventional Commits (e.g. `fix(api): ...`, `Refactor ...`). Prefer `type(scope): summary` (example: `fix(proxy): handle tool_call_id mapping`).
- PRs should include: what changed, how to test (command or `curl` snippet), config/env updates (`.env.example`/`README.md`), and confirmation that no secrets (`.env`, tokens) are included. Docs in this repo are primarily Chinese—keep wording consistent.

## (Optional) Security & Configuration Tips

- Treat `.env` as sensitive; never commit keys/tokens. If you add new env vars, update `.env.example` and mention them in `README.md`.
- Avoid logging sensitive headers/body; prefer minimal, redacted diagnostics.

## (Optional) Agent-Specific Notes

- When using Codex/agents here: keep user-facing replies in Chinese, prefer `gh` for GitHub workflows, and use AST-based search for structural code queries.
