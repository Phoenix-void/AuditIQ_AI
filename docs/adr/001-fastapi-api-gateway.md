# ADR-001: FastAPI for API Gateway

- Status: Accepted
- Date: 2026-07-07

## Context

AuditIQ requires an API gateway that supports asynchronous request handling, structured schema validation, clear API documentation, and integration with long-running AI workflows.

## Decision

Use FastAPI as the primary backend API gateway framework.

## Rationale

- Native support for asynchronous workflows fits SSE updates and AI orchestration.
- Pydantic-based validation aligns with the structured JSON requirements for generated reports.
- Automatic OpenAPI generation improves API visibility during rapid delivery.
- The framework fits a modular route, service, and repository architecture.

## Alternatives Considered

- Express: flexible, but weaker built-in validation and structure for this use case.
- Django: mature ecosystem, but heavier than needed for an async-first gateway.

## Consequences

- The backend should standardize around Pydantic models and explicit dependency injection.
- Async patterns need to be used consistently to avoid blocking long-running flows.
- Team conventions should keep routing thin and business logic in services.
