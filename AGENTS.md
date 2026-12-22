# ⚙️ Project Guide for Nyx Rest API

This file contains critical, non-obvious context for working in the `nyx_rest` repository.

## 🚀 Workflow & Startup

- Config is loaded by `pydantic-settings` in `sources/config.py` from environment variables and `sources/.env` (gitignored). A local `sources/.env` exists with real-looking credentials — never print, copy, or commit it.
- `sources/startrest.sh` is a **local, gitignored** helper (the README says to create it). It exports env vars and then runs the app. Prefer env vars / `sources/.env` over relying on it.
- Run locally from `sources/`: `python nyx_rest_api_plus.py` (dev server on port **5001**). Production/Compose runs `gunicorn -b 0.0.0.0:8000 nyx_rest_api_plus:app`.
- Service dependencies: Redis, PostgreSQL, Elasticsearch/OpenSearch, and ActiveMQ/STOMP must be reachable. Startup blocks on ES (`getELKVersion`, `refresh_translations`) and opens a STOMP connection, so the process fails fast when a backend is down.
- Current version lives in `sources/state.py` (`VERSION = "3.21.10"`); the version in `README.md` is stale.

## 🧱 Architecture & Boundaries

- Entry point `sources/nyx_rest_api_plus.py`: builds the Flask + Flask-RESTX app, opens Redis/STOMP/ES clients, then registers route modules and scans extensions.
- HTTP routes are split by concern under `sources/routes/` (`misc.py`, `auth.py`, `files.py`, `data.py`), each exposing a `register(...)` called from the entry point. Add new endpoints there.
- `sources/config.py` (`Settings`) is the single source of config. `sources/state.py` holds global mutable runtime state — import the module and read `state.x` for values that get reassigned, rather than `from state import x`.
- **Extension plugins**: any `sources/lib/ext*.py` file is auto-imported at startup and must expose `config(api, conn, es, redisserver, token_required)`. `ext_test.py` is the minimal template; `ext_woop.py` is a real example. The filename must contain `ext`.
- Auth/privileges are enforced by the `@token_required(*roles)` decorator in `sources/middleware.py`. Tokens and API keys are passed as **query parameters** (`?token=...`, `?apikey=...`), not headers. Responses use the body envelope `{"error": "..."}` where `error == ""` means success.
- Relevant helpers: `helpers/disk_helper.py` (path/privilege checks), `helpers/sql_queries.py` (parameterized CRUD builders), `auth/double_phase.py`, `db_postgres.py`, `es_helpers.py`, `pg_common.py`, `kibana_helpers.py`.

## 📦 Technology Stack & Tooling

- `sources/requirements7.txt` is the current dependency set (Flask 3 / Werkzeug 3, `flask-restx`, `opensearch-py`, `psycopg2-binary`, `pyodbc`, `stomp.py`, `redis`, `cachetools`, `pydantic-settings`). `sources/requirements.txt` is legacy (Flask 1, `flask-restplus`, Elasticsearch 6) — do not install it.
- Generic SQL CRUD for PostgreSQL and SQL Server must stay parameterized and identifier-quoted via `helpers/sql_queries.py`; tests assert this.
- Data often crosses multiple services (broker → Flask → Redis/ES/PG). When data is missing, check every layer, not just the immediate service.

## 🧪 Testing

- Tests are stdlib `unittest` under `tests/` and need **no** external services (they use fakes). Run from the repo root:
  ```bash
  python3 -m unittest discover -s tests -v
  ```
- Each test module inserts `sources/` onto `sys.path` itself. There is no pytest config, conftest, or test-requirements file.
- Coverage focuses on security-sensitive pure helpers: path-traversal/symlink guards (`test_file_access.py`), parameterized SQL (`test_sql_queries.py`), and 2FA code consumption (`test_double_phase.py`). Add unit tests for new logic in `helpers/` and `lib/`.

## 🐳 Containers & CI

- CI (`.github/workflows/build-container.yml`) builds `Dockerfile7` (Python 3.11 Alpine + Microsoft ODBC for SQL Server) for `linux/amd64` and `linux/arm64`, pushing `snuids/nyx_rest:<full commit message>` on `master` pushes (Markdown-only changes ignored). Use version-only commit messages like `v3.21.10` so the tag stays valid.
- `Dockerfile` (Python 3.7) and `Dockerfilehelper` (runs `nyx_rest_helper.py`) are legacy/secondary. Note the deployment repo currently pins a differently named image (`snuids/nyx_restapi_7`), so confirm the intended registry/tag when releasing.
