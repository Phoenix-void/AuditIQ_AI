# Frontend Workspace

React 19 + Vite + TypeScript client for AuditIQ.

## Concerns

- Public marketing site (hero, ROI calculator, pricing, FAQ, testimonials)
- Authenticated dashboard and strategy report viewer
- Onboarding and audit intake flows
- Shared UI system based on Tailwind CSS

## Local setup

```bash
npm install
cp .env.example .env
```

## Scripts

```bash
npm run dev        # start Vite dev server (proxies /api to backend)
npm run build      # type-check + production build to dist/
npm run preview    # preview the production build
npm run lint       # eslint
npm test -- --run  # run the unit/component test suite
npm run test:e2e   # Playwright end-to-end tests
```

## Notes

The Vite dev server proxies `/api` to `http://localhost:8000`, keeping the SPA and API same-origin for reliable auth and file downloads.
