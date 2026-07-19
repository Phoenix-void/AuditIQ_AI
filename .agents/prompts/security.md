# Security Build Prompt

Use this prompt when implementing authentication, authorization, data protection, or security controls.

## Goals

- Build with OWASP Top 10 mitigations from the start.
- Protect credentials, uploaded files, tokens, and generated reports.

## Standards

- Validate every external input.
- Prefer ORM-backed queries and avoid raw SQL unless there is a reviewed exception.
- Use short-lived access tokens and secure refresh handling.
- Log sensitive access events without leaking secrets.
- Consider prompt injection, rate-limit abuse, XSS, CSRF, and insecure file handling in every relevant feature.

## Deliverables

- security-aware implementation
- validation and authorization checks
- audit trail considerations
- compliance notes where relevant
