# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-07-19

### Added
- Initial production-ready MVP release (tagged `v1.0.0`).
- FastAPI backend with JWT auth, refresh flow, and role-aware guards.
- React 19 + Vite + TypeScript frontend with Tailwind design system.
- Marketing landing page (hero, ROI calculator, pricing, FAQ, testimonials).
- Authenticated dashboard with KPI metrics and audit management table.
- Multi-step audit intake wizard with file upload and AI pipeline (OpenAI primary, Gemini fallback).
- Strategy report viewer with section navigation, ROI analytics, roadmap, and priority matrix.
- PDF report export with secure download tracking.
- Subscription billing via Stripe (checkout + webhook lifecycle) with plan quotas.
- Workspace collaboration (membership, invites, shared access).
- Notifications (in-app + email), analytics (PostHog), and error monitoring (Sentry).
- Security, privacy, and compliance controls (data-access logging, GDPR/CCPA erasure).
- Full test coverage: 146 backend tests, 56 frontend tests, 5 Playwright E2E flows.
- CI workflows (lint, typecheck, test, build) and security scanning (gitleaks, pip-audit, npm audit, bandit).
- Docker/Compose deployment assets, Nginx config, and environment documentation.

### Fixed
- Dashboard now redirects to login on `401` instead of logging unauthorized errors.
- Hero CTAs wired to navigation; guided tour made dismissible.

## [Unreleased]

### Planned (Post-MVP Roadmap)
- v2.0: Expanded HITL review workflows, comparative audit dashboards, matured Stripe billing.
- v3.0: Full workspace access structures, co-branding/white-label panels.
- v4.0: Outbound webhook integrations (Jira, Slack, Salesforce).
- v5.0: Historical telemetry charts and benchmarks.
- v6.0: Voice AI operational intake agents.
- v7.0: Multi-agent workflow automation.
