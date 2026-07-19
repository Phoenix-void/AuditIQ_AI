# Backend Workspace

This directory hosts the FastAPI API gateway beginning in Phase `0.3`.

## Backend capabilities

- auth and user management
- audit orchestration and AI pipeline integration
- billing, workspaces, notifications, and reporting APIs
- database access, background jobs, and event handling

## Queue conventions

- Queue names use the `AUDITIQ_QUEUE_PREFIX` environment variable and default to `auditiq`.
- The base audit worker is registered under the `auditiq:audit` queue name.

## Migration workflow

Run the initial schema migration with:

```bash
DATABASE_URL=sqlite:///./auditiq.db python -m alembic upgrade head
```

## Validation commands

```bash
python -m pytest
python -m pytest tests/test_logging.py tests/test_queue.py tests/test_migrations.py
```
