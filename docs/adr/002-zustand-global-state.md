# ADR-002: Zustand for Global Frontend State

- Status: Accepted
- Date: 2026-07-07

## Context

The frontend needs lightweight shared state for authentication, onboarding progress, feature flags, and cross-page UI concerns without creating unnecessary boilerplate or broad rerender costs.

## Decision

Use Zustand for global frontend state management.

## Rationale

- Minimal API surface keeps the frontend easier to maintain.
- Hook-based usage fits React ergonomics well.
- It avoids the ceremony of Redux Toolkit for the current expected complexity.
- Persistence middleware supports auth and onboarding continuity where appropriate.

## Alternatives Considered

- Redux Toolkit: powerful, but introduces more ceremony than needed at this stage.
- React Context alone: acceptable for small state, but less ergonomic for broader app-wide state sharing.

## Consequences

- Global state should remain intentionally small and not replace local component state.
- Store slices should be domain-oriented and typed.
- Async side effects should stay in services or explicit actions rather than being scattered in components.
