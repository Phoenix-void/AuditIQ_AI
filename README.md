# AuditIQ

AuditIQ is an enterprise-grade AI Business Transformation Advisor SaaS platform. It helps businesses analyze operations, identify manual bottlenecks, assess AI readiness, and generate implementation-ready transformation plans with ROI forecasts and phased execution roadmaps.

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
