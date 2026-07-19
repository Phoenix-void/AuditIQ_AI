# ADR-003: Tailwind CSS and shadcn/ui for Design System

- Status: Accepted
- Date: 2026-07-07

## Context

AuditIQ needs a fast, consistent UI system with accessible primitives, dark-theme styling control, and low runtime overhead for a premium dashboard and marketing experience.

## Decision

Use Tailwind CSS for styling and shadcn/ui as the component primitive foundation.

## Rationale

- Tailwind enables consistent utility-based styling without runtime CSS overhead.
- shadcn/ui provides accessible building blocks based on proven primitives while preserving implementation control.
- The combination supports rapid iteration on a custom premium interface without heavy abstraction lock-in.
- The stack aligns with the roadmap requirement for accessibility and maintainability.

## Alternatives Considered

- Styled Components: flexible, but adds runtime styling overhead.
- Sass-only approach: workable, but provides fewer guardrails for consistent design system usage.

## Consequences

- Shared design tokens must be defined early and applied consistently.
- Components should be composed from accessible primitives rather than custom one-off widgets by default.
- Motion and visual polish should be added carefully to preserve performance.
