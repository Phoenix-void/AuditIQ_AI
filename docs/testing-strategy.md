# Testing Strategy

This document defines the testing strategy for the AuditIQ platform, covering unit, integration, and E2E tests.

## Test Pyramid

```
        /\
       /E2E\          <- Few, high-value user journeys
      /------\
     /Integ.\        <- API + DB integration tests
    /----------\
   /   Unit     \     <- Many fast, isolated unit tests
  /--------------\
```

## Test Types

### 1. Unit Tests (Backend)

**Location**: `apps/backend/tests/unit/`

**Purpose**: Test individual functions and classes in isolation.

**Coverage**:
- Formula logic (ROI calculations, savings projections)
- Token counting and cost estimation
- Service-layer business logic
- Utility functions
- Validation logic

**Example**:
```python
def test_calculate_roi_savings() -> None:
    from app.services.roi import calculate_savings
    result = calculate_savings(employees=100, manual_hours=40, hourly_rate=50)
    assert result > 0
```

### 2. Integration Tests (Backend)

**Location**: `apps/backend/tests/integration/`

**Purpose**: Test API endpoints with database interactions.

**Coverage**:
- Auth flows (register, login, refresh)
- Audit creation and retrieval
- Report generation
- Billing and subscription
- File upload and storage

**Example**:
```python
def test_auth_register_and_login() -> None:
    init_db()
    client = TestClient(app)
    payload = {"email": "auth@example.com", "password": "Password123!"}
    register_response = client.post("/api/v1/auth/register", json=payload)
    assert register_response.status_code == 200
    login_response = client.post("/api/v1/auth/login", json=payload)
    assert login_response.status_code == 200
```

### 3. E2E Tests (Frontend)

**Location**: `apps/frontend/e2e/`

**Purpose**: Test complete user journeys in a browser.

**Coverage**:
- Registration → Onboarding → First Audit → Report View → PDF Download
- Login → Dashboard → Audit List → Report View
- Pricing → Checkout → Subscription Activation

**Example** (Playwright):
```typescript
test('user can register and complete onboarding', async ({ page }) => {
    await page.goto('/register');
    await page.fill('[name="email"]', 'test@example.com');
    await page.fill('[name="password"]', 'Password123!');
    await page.click('button[type="submit"]');
    await expect(page).toHaveURL('/onboarding');
});
```

## Test Organization

### Backend Structure

```
apps/backend/tests/
├── unit/              # Fast, isolated unit tests
│   ├── test_formulas.py
│   ├── test_tokens.py
│   └── test_validation.py
├── integration/       # API + DB integration tests
│   ├── test_auth.py
│   ├── test_audits.py
│   └── test_reports.py
├── conftest.py        # Shared fixtures
└── pytest.ini         # Test configuration
```

### Frontend Structure

```
apps/frontend/
├── src/
│   ├── components/
│   │   └── __tests__/    # Component unit tests
│   └── pages/
│       └── __tests__/    # Page component tests
├── e2e/                  # Playwright E2E tests
│   ├── auth.spec.ts
│   ├── audit.spec.ts
│   └── billing.spec.ts
└── vitest.config.ts      # Test configuration
```

## Test Configuration

### Backend (pytest.ini)

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --cov=app --cov-report=term-missing
```

### Frontend (vitest.config.ts)

```typescript
export default defineConfig({
    test: {
        environment: 'jsdom',
        globals: true,
        setupFiles: './src/test/setup.ts',
        include: ['src/**/*.test.ts', 'src/**/*.test.tsx', 'e2e/**/*.spec.ts'],
    },
});
```

## Coverage Targets

| Component | Unit Coverage | Integration Coverage |
|-----------|--------------|---------------------|
| Auth | 90% | 100% |
| Audits | 85% | 95% |
| Reports | 85% | 95% |
| Billing | 80% | 90% |
| Storage | 90% | 100% |

## CI/CD Integration

Tests run automatically on:
- Every push to `main` and `develop`
- Every pull request
- Nightly scheduled runs for E2E tests

### CI Pipeline

```yaml
jobs:
  backend-tests:
    steps:
      - run: cd apps/backend && pytest
  frontend-tests:
    steps:
      - run: cd apps/frontend && npm run test
  e2e-tests:
    steps:
      - run: cd apps/frontend && npm run test:e2e
```

## Best Practices

1. **Test naming**: `test_<what>_<scenario>_<expected>()`
2. **Fixtures**: Use pytest fixtures for shared setup
3. **Isolation**: Each test should be independent
4. **Mocking**: Mock external services (LLM, Stripe, email)
5. **Data cleanup**: Use transactions or cleanup fixtures
6. **Fast feedback**: Unit tests should run in <1s each
7. **Meaningful assertions**: Test behavior, not implementation

## Running Tests

### Backend
```bash
cd apps/backend
python -m pytest                    # All tests
python -m pytest tests/unit/       # Unit tests only
python -m pytest tests/integration/ # Integration tests only
python -m pytest --cov=app          # With coverage
```

### Frontend
```bash
cd apps/frontend
npm run test          # Unit tests
npm run test:e2e     # E2E tests
npm run test:coverage # With coverage
```
