# Backend Workspace

FastAPI service and API gateway for AuditIQ.

## Capabilities

- Authentication & user management (JWT, refresh, password reset)
- Audit orchestration and AI pipeline integration (OpenAI primary, Gemini fallback)
- Billing (Stripe checkout + webhook lifecycle), workspaces, notifications, reporting
- Database access (SQLAlchemy + Alembic), Celery background jobs, event handling

## Local setup

```bash
python -m venv ../../.venv
../../.venv/Scripts/activate        # Windows
# source ../../.venv/bin/activate    # macOS/Linux
pip install -r requirements.txt
cp .env.example .env
```

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

## Migrations

```bash
# SQLite dev (default)
python -m alembic upgrade head
```

## Tests & validation

```bash
python -m pytest -q
python -m py_compile $(git ls-files '*.py')
```

## Queue conventions

- Queue names use the `AUDITIQ_QUEUE_PREFIX` environment variable and default to `auditiq`.
- The base audit worker is registered under the `auditiq:audit` queue name.
- Run a worker with `celery -A celery_worker.celery_app worker --loglevel=info`.
