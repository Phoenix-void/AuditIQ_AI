# Environment Configuration

AuditIQ is configured entirely through environment variables (loaded via
Pydantic Settings from a `.env` file or the host environment).

## Local development

Copy `.env.example` to `apps/backend/.env` and use the defaults:

```
DATABASE_URL=sqlite:///./auditiq.db
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=auditiq-dev-secret   # rotate in any shared environment
APP_ENV=development
```

Frontend dev server runs on `http://localhost:5173` and talks to the backend
at `http://localhost:8000/api/v1` (hardcoded in `src/lib/*` helpers).

## Staging

- `APP_ENV=staging`
- `DATABASE_URL` points to a dedicated Supabase/Postgres instance
- `REDIS_URL` points to a managed Redis instance
- Set `JWT_SECRET_KEY`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`
- Optional: `POSTHOG_API_KEY`, `SENTRY_DSN`

## Production

- `APP_ENV=production`
- Use a strong `JWT_SECRET_KEY` (>= 32 bytes)
- `DATABASE_URL` uses Supabase Postgres with TLS
- `REDIS_URL` uses a managed Redis with auth
- Configure Stripe live keys and webhook secret
- Enable `POSTHOG_API_KEY` and `SENTRY_DSN` for observability
- Serve the frontend behind HTTPS with HSTS (enforced by security middleware)

## Required secrets reference

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | Primary database connection |
| `REDIS_URL` | Queue / cache / rate-limit store |
| `JWT_SECRET_KEY` | Signs access/refresh tokens |
| `OPENAI_API_KEY` / `GEMINI_API_KEY` | AI provider credentials |
| `STRIPE_SECRET_KEY` / `STRIPE_WEBHOOK_SECRET` | Billing |
| `SMTP_*` | Transactional email |
| `POSTHOG_API_KEY` / `SENTRY_DSN` | Observability (optional) |
