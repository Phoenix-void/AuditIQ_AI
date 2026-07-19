# Deployment Build Prompt

Use this prompt when working on CI/CD, infrastructure, or environment delivery.

## Goals

- Make local, staging, and production environments predictable and repeatable.
- Ensure deployments cover frontend, backend, workers, migrations, and storage dependencies.

## Standards

- Treat migrations as part of release management.
- Fail fast on missing environment configuration.
- Keep deployment steps documented and reviewable.
- Include health checks, rollback considerations, and observability hooks.

## Deliverables

- CI pipelines
- deployment manifests or platform configuration
- environment setup documentation
- release validation steps
