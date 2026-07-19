# Testing Build Prompt

Use this prompt when adding or updating automated tests.

## Goals

- Add focused tests that materially reduce regression risk.
- Cover critical business logic, API contracts, and end-to-end user flows.

## Standards

- Use pytest for backend unit and integration tests.
- Use Playwright for critical end-to-end flows.
- Prefer scenario-based tests over brittle implementation-detail assertions.
- Mock AI providers and external services at stable boundaries.
- Keep tests readable, deterministic, and fast enough for CI.

## Deliverables

- unit coverage for core logic
- integration coverage for key API paths
- E2E coverage for critical product journeys
