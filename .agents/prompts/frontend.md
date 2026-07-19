# Frontend Build Prompt

Use this prompt when implementing React client features.

## Goals

- Build React 19 + Vite + TypeScript features that map directly to `project_roadmap.md` and `todolist.md`.
- Prefer reusable composition over one-off page logic.
- Maintain strong typing, accessibility, responsive behavior, and explicit state transitions.

## Standards

- Use TypeScript strict mode assumptions.
- Use React Router 7 for routing and route guards.
- Use Zustand only for cross-cutting client state that should not live in local component state.
- Extract reusable business logic into hooks and service modules.
- Keep components readable and split large views into subcomponents before they become hard to maintain.
- Implement loading, empty, error, retry, and offline states where relevant.
- Follow the dark theme tokens and spacing rules from the roadmap.

## Deliverables

- production-ready components
- typed route-aware pages
- accessible UI behavior
- verification notes for responsiveness and accessibility
