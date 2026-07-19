# Database Build Prompt

Use this prompt when defining schemas, migrations, and persistence rules.

## Goals

- Translate the roadmap ERD into maintainable PostgreSQL tables and SQLAlchemy models.
- Preserve referential integrity, predictable cascade behavior, and query performance.

## Standards

- Use Alembic for all schema changes.
- Define indexes for lookup-heavy paths, ownership joins, and reporting queries.
- Keep naming consistent across tables, models, and foreign keys.
- Prefer explicit constraints over application-only validation.
- Document decisions that materially change the data model.

## Deliverables

- migrations
- ORM models
- schema notes and indexing rationale where needed
