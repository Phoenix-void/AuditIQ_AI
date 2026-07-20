# AuditIQ

> AI Business Transformation Advisor — analyze operations, surface automation opportunities, and generate implementation-ready transformation plans with ROI forecasts and phased roadmaps.

AuditIQ is an open-source, production-ready SaaS platform that helps businesses identify manual bottlenecks, assess AI readiness, and produce executive-grade strategy reports. It pairs a FastAPI backend (AI pipeline, billing, workspaces, compliance) with a React 19 + TypeScript frontend (marketing site, authenticated dashboard, audit intake, and report viewer).

![AuditIQ](https://img.shields.io/badge/status-v1.0.0-success) ![License: MIT](https://img.shields.io/badge/license-MIT-blue) ![CI](https://img.shields.io/badge/CI-passing-brightgreen)

> **Screenshots:** Product screenshots will be added to `docs/screenshots/` in a future update. The app is fully runnable locally — see [Running Locally](#running-locally).

## Features

- **Marketing site** — hero, interactive ROI calculator, pricing, FAQ, testimonials, SEO metadata.
- **Authentication** — registration, login, refresh flow, forgot/reset password, protected routes.
- **Onboarding** — guided industry/company-size/pain-point wizard with a first-run product tour.
- **Dashboard** — KPI metrics (completed audits, estimated savings, draft audits), plan/quota status, and an auditable audit table with search, filter, sort, and pagination.
- **Audit generator** — multi-step intake wizard with file upload (PDF/DOCX/XLSX/PNG/JPEG/TXT), AI analysis (OpenAI primary, Gemini fallback), and live processing progress.
- **Strategy reports** — executive summary, ROI analytics, implementation roadmap, priority matrix, and timeline; section-level regeneration and human-in-the-loop (HITL) approval.
- **PDF export** — branded, page-break-aware PDF generation with secure download tracking.
- **Billing** — Stripe checkout and webhook lifecycle with plan tiers, entitlements, and audit quotas.
- **Workspaces** — membership, invites, roles, and shared audit/report access.
- **Notifications & analytics** — in-app + email notifications, PostHog product analytics, Sentry error monitoring.
- **Security & compliance** — ORM-only queries, prompt-injection sanitization, rate limiting, data-access logging, and GDPR/CCPA data erasure.

## Tech Stack

| Layer        | Technology |
|--------------|------------|
| Frontend     | React 19, Vite 5, TypeScript (strict), React Router 7, Zustand, Tailwind CSS, Zod |
| Backend      | FastAPI, Pydantic, SQLAlchemy 2.0, Alembic |
| Data         | Supabase PostgreSQL, Supabase Storage, Redis |
| Async        | Celery workers |
| Payments     | Stripe |
| AI           | OpenAI (primary), Google Gemini (fallback) |
| Observability| PostHog, Sentry |
| Infra        | Docker, Docker Compose, Nginx |

## Repository Structure

```text
auditiq/
├── apps/
│   ├── backend/            # FastAPI service, API gateway, workers
│   │   ├── app/            # Application code (routers, services, models, pipelines)
│   │   ├── alembic/        # Database migrations
│   │   └── tests/          # Unit + integration tests
│   └── frontend/           # React + Vite client
│       ├── src/
│       │   ├── components/ # Reusable UI (Button, Card, Hero, etc.)
│       │   ├── pages/      # Route pages
│       │   ├── lib/        # Analytics, billing, workspace, observability helpers
│       │   ├── store/      # Zustand auth store
│       │   └── test/       # Unit/component tests
│       └── e2e/            # Playwright end-to-end tests
├── deployment/             # Dockerfiles, compose, nginx, env docs
├── docs/
│   ├── adr/                # Architecture Decision Records
│   └── *.md                # Setup and strategy docs
├── scripts/               # Developer automation (bootstrap, validate, security scan)
├── .agents/prompts/       # Domain build instructions
├── .github/workflows/     # CI + security scanning
└── project_roadmap.md     # Master product & architecture spec
```

## Prerequisites

- **Node.js** 20+
- **Python** 3.12+
- **Redis** (optional locally; the event bus fails open when unavailable)
- **Supabase** PostgreSQL + Storage (optional locally; SQLite is used for dev)
- **Stripe / OpenAI / Gemini / PostHog / Sentry** API keys (all optional — features degrade gracefully without them)

## Installation

```bash
# 1. Clone
git clone https://github.com/Phoenix-void/AuditIQ_AI.git
cd AuditIQ_AI

# 2. Backend
cd apps/backend
python -m venv ../../.venv
../../.venv/Scripts/activate        # Windows
# source ../../.venv/bin/activate    # macOS/Linux
pip install -r requirements.txt
cp .env.example .env                 # fill in secrets as needed

# 3. Frontend
cd ../frontend
npm install
cp .env.example .env
```

## Environment Variables

Copy `.env.example` in `apps/backend` and `apps/frontend` to `.env` and adjust. Key variables:

**Backend (`apps/backend/.env`)**

| Variable | Purpose |
|----------|---------|
| `AUDITIQ_DATABASE_URL` | SQLAlchemy DB URL (SQLite default, Supabase in prod) |
| `AUDITIQ_REDIS_URL` | Redis connection for cache/queue |
| `AUDITIQ_JWT_SECRET` | Secret for signing JWTs |
| `AUDITIQ_OPENAI_API_KEY` / `AUDITIQ_GEMINI_API_KEY` | AI providers (optional) |
| `AUDITIQ_STRIPE_SECRET_KEY` / `AUDITIQ_STRIPE_WEBHOOK_SECRET` | Billing (optional) |
| `AUDITIQ_SUPABASE_URL` / `AUDITIQ_SUPABASE_SERVICE_ROLE_KEY` | Storage (optional) |
| `POSTHOG_API_KEY` / `SENTRY_DSN` | Observability (optional) |

**Frontend (`apps/frontend/.env`)**

| Variable | Purpose |
|----------|---------|
| `VITE_API_BASE_URL` | Backend API base (default `http://localhost:8000/api/v1`) |
| `VITE_POSTHOG_KEY` / `VITE_SENTRY_DSN` | Observability (optional) |
| `VITE_STRIPE_PUBLISHABLE_KEY` | Billing (optional) |

> Never commit real `.env` files. They are git-ignored. See `.gitleaks.toml` for the secret-scanning policy.

## Running Locally

```bash
# Terminal 1 — backend (from apps/backend, venv active)
uvicorn app.main:app --reload --port 8000

# Terminal 2 — frontend (from apps/frontend)
npm run dev
```

Open http://localhost:5173. The Vite dev server proxies `/api` to the backend, so the SPA and API are same-origin (no CORS issues, reliable file downloads).

## Build

```bash
# Frontend
cd apps/frontend && npm run build      # outputs to dist/

# Backend (no build step; run with uvicorn)
# Docker images are provided in deployment/
```

## Testing

```bash
# Backend (146 tests)
cd apps/backend && python -m pytest -q

# Frontend (56 unit/component tests)
cd apps/frontend && npm test -- --run

# End-to-end (Playwright, 5 flows)
cd apps/frontend && npx playwright install --with-deps && npm run test:e2e
```

## Linting & Type Checking

```bash
# Frontend
cd apps/frontend && npm run lint
cd apps/frontend && npx tsc --noEmit -p tsconfig.app.json

# Backend
cd apps/backend && python -m py_compile $(git ls-files '*.py')
```

## Deployment

Docker Compose brings up the backend, frontend, Nginx reverse proxy, Redis, and (optionally) Postgres. See `deployment/README.md` and `deployment/ENV.md` for full instructions, including Supabase provisioning and Stripe webhook setup.

## Roadmap

The post-MVP roadmap (`project_roadmap.md`, Phase 12) includes:

- **v2.0** — Expanded HITL review workflows, comparative audit dashboards, matured Stripe billing.
- **v3.0** — Full workspace access structures, co-branding/white-label panels.
- **v4.0** — Outbound webhook integrations (Jira, Slack, Salesforce).
- **v5.0** — Historical telemetry charts and benchmarks.
- **v6.0** — Voice AI operational intake agents.
- **v7.0** — Multi-agent workflow automation.

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for branching strategy, Conventional Commits, and the development workflow. Run the full validation suite (`scripts/security-scan.ps1` and the test commands above) before opening a pull request.

## Security

Security issues should be reported privately. This repository ships with:

- `.gitleaks.toml` — secret detection policy (run via `scripts/security-scan.ps1` or the GitHub Security workflow).
- OWASP-aware middleware (CORS, secure headers, request-size limits, rate limiting).
- ORM-only queries, prompt-injection sanitization, and audit logging.

## License

[MIT](LICENSE) © 2026 AuditIQ

## Current Status

The repository is now in the early implementation phase of delivery.

- `project_roadmap.md` remains the master product and architecture specification.
- `todolist.md` is the execution tracker and working source of truth for build progress.
- Phase `0.1` establishes repository planning, documentation, prompts, ADRs, and baseline project structure.
- Phase `0.2` now has a working React + Vite frontend shell, a Tailwind-based landing experience, and a FastAPI backend with health endpoints, SQLAlchemy models, auth endpoints, and a user service/repository layer.- The frontend now includes an auth-aware login flow, protected routing, persistent token handling, an onboarding screen, a marketing landing experience with pricing and FAQ content, a dashboard workspace shell, and a new audit-generation entry experience.
## Planned Stack

- Frontend: React 19, Vite, TypeScript, React Router 7, Zustand, Tailwind CSS, Framer Motion, shadcn/ui
- Backend: FastAPI, Pydantic, SQLAlchemy, Alembic
- Data: Supabase PostgreSQL, Supabase Storage, Redis
- Async Processing: Celery workers
- Payments: Stripe
- Observability: PostHog, Sentry
- AI Layer: OpenAI primary, Gemini fallback

## Repository Layout

```text
apps/
  backend/        FastAPI service and API gateway
  frontend/       React application
packages/
  shared/         Shared schemas, types, and cross-app utilities
docs/
  adr/            Architecture Decision Records
deployment/       Deployment manifests, infra notes, and release assets
scripts/          Developer automation and validation scripts
.agents/prompts/  Domain-specific build instructions for future implementation
```

## Getting Started

### 1. Review the product definition

Read `project_roadmap.md` to understand the complete platform scope, constraints, and architecture.

### 2. Follow the execution tracker

Work from `todolist.md` in order. Do not start dependent tasks before their prerequisites are complete.

### 3. Use the foundation scripts

From the repository root:

```powershell
./scripts/bootstrap-workspace.ps1
./scripts/validate-foundation.ps1
```

## Delivery Phases

- Phase 0: Repository foundation and project setup
- Phase 1: Core data model and platform services
- Phase 2: Identity, authentication, and onboarding
- Phase 3: Landing page and marketing layer
- Phase 4: User dashboard workspace
- Phase 5: Audit generator and AI pipeline
- Phase 6: Strategy report viewer and exports
- Phase 7: Subscription, billing, and usage controls
- Phase 8: Workspace collaboration
- Phase 9: Notifications, analytics, and observability
- Phase 10: Security, privacy, and compliance
- Phase 11: Testing and release readiness
- Phase 12: Post-MVP roadmap

## Development Rules

- Keep implementation aligned with `project_roadmap.md`.
- Treat `todolist.md` as the execution checklist and completion ledger.
- Avoid placeholder code and unfinished TODO comments.
- Prefer simple, explicit architecture and reusable abstractions.
- Verify accessibility, performance, security, and documentation as part of completion.

## Contribution Workflow

Branching, contribution rules, and Conventional Commits guidance live in `CONTRIBUTING.md`.

## Architecture Decisions

Accepted core architecture decisions are recorded in `docs/adr/`.
