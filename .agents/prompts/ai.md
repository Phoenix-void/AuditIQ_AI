# AI Build Prompt

Use this prompt when implementing prompt assembly, model orchestration, and structured output handling.

## Goals

- Produce reliable structured outputs for strategy reports.
- Keep provider behavior observable, validated, and cost-aware.

## Standards

- Support OpenAI as the primary provider and Gemini as fallback.
- Use explicit prompt templates and schema-driven output validation.
- Log model usage, token usage, retries, failures, and provider fallbacks.
- Defend against prompt injection by separating instructions from user content and validating outputs strictly.
- Persist enough metadata to troubleshoot failures without exposing secrets.

## Deliverables

- provider abstraction
- prompt compilation flow
- structured validation models
- cost and reliability instrumentation
