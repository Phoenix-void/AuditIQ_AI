# Contributing to AuditIQ

## Principles

- Build against `project_roadmap.md` and the tracked execution order in `todolist.md`.
- Complete dependent work in sequence and update the checklist when a task is truly done.
- Avoid placeholder code, mock production paths, and unfinished TODO comments.
- Keep changes small, explicit, documented, and production-oriented.

## Branch Strategy

- `main`: production-ready code only
- `develop`: integration branch for active delivery
- `feature/*`: feature development branches such as `feature/auth-registration`
- `bugfix/*`: production defect or stabilization work such as `bugfix/pdf-pagebreaks`
- `chore/*`: repository maintenance and tooling updates when needed

## Suggested Workflow

1. Start from the next unchecked item in `todolist.md`.
2. Create a branch from `develop` using the appropriate prefix.
3. Implement the task completely, including docs, validation, and relevant tests.
4. Run local checks before opening a merge request.
5. Update `todolist.md` to mark the task complete only after verification passes.
6. Open a merge request with a clear summary, impacted areas, and verification notes.

## Commit Format

Use Conventional Commits.

### Allowed prefixes

- `feat:` for new user-facing or platform features
- `fix:` for defect corrections
- `refactor:` for internal restructuring without behavior change
- `docs:` for documentation updates
- `test:` for test additions or changes
- `chore:` for tooling, scripts, or maintenance tasks
- `build:` for build and dependency pipeline changes
- `ci:` for CI/CD workflow changes

### Examples

- `feat: add backend workspace scaffold`
- `docs: define contribution and branch workflow`
- `chore: add repository foundation scripts`

## Pull Request Expectations

Every change should include:

- a concise description of the problem and solution
- linked checklist item or roadmap area
- verification steps performed
- screenshots or recordings for UI changes when applicable
- notes about security, performance, or accessibility impacts when relevant

## Quality Gate

Before merging, verify the following:

- code and configuration are free of placeholder logic
- linting and formatting checks pass
- types and validation pass
- relevant tests pass
- documentation stays current
- no secrets are committed
- accessibility and responsive behavior are considered for UI work
