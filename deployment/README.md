# Deployment Assets

Infrastructure manifests, deployment configuration, and release support assets for AuditIQ.

## Contents

- `Dockerfile.backend` / `Dockerfile.frontend` — container images for each app.
- `docker-compose.yml` — local/orchestrated stack (backend, frontend, Nginx, Redis, Postgres).
- `nginx.conf` — reverse proxy configuration (TLS, caching, API routing).
- `ENV.md` — full environment variable reference for every service.

## Quick start

```bash
docker compose up --build
```

See `ENV.md` for required secrets (database, Redis, JWT, Stripe, AI providers, Supabase, observability). For Supabase provisioning and Stripe webhook setup, refer to `docs/supabase-setup.md` and `docs/cloudinary-setup.md`.
