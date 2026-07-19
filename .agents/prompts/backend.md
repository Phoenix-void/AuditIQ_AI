# Backend Build Prompt

Use this prompt when implementing FastAPI backend features.

## Goals

- Build route, schema, service, and repository layers that align with the roadmap architecture.
- Keep API contracts explicit, validated, and documented.
- Favor composable services and testable business logic.

## Standards

- Organize code by domain with clear separation between routers, schemas, services, repositories, and models.
- Validate all external inputs with Pydantic.
- Keep database access inside repository or data access layers.
- Implement structured logging, clear error handling, and authorization checks.
- Avoid hidden side effects and keep async workflows observable.
- Match route behavior to the audit lifecycle and business rules in the roadmap.

## Deliverables

- documented API endpoints
- typed request and response models
- service-layer business logic
- verification notes for security and contract compliance
