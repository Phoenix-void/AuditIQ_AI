import { defineConfig, devices } from '@playwright/test';

/**
 * Playwright E2E configuration for AuditIQ.
 *
 * The backend is started with AI mock mode enabled (no external API keys
 * required) so the full audit -> report -> PDF flow is exercisable offline.
 * The frontend is served by Vite's dev server which proxies API calls to the
 * backend at http://localhost:8000.
 */
export default defineConfig({
  testDir: './e2e',
  timeout: 60_000,
  expect: { timeout: 10_000 },
  fullyParallel: false,
  workers: 1,
  reporter: [['list'], ['html', { outputFolder: 'playwright-report', open: 'never' }]],
  use: {
    baseURL: 'http://localhost:5173',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: [
    {
      command:
        'cmd /c "cd /d c:/Users/moccy/OneDrive/Documents/auditiq/apps/backend && set AI_MOCK_MODE=true&& set DATABASE_URL=sqlite:///./e2e_test.db&& c:/Users/moccy/OneDrive/Documents/auditiq/.venv/Scripts/python.exe -m uvicorn app.main:app --port 8000 --log-level warning"',
      url: 'http://localhost:8000/api/v1/health',
      reuseExistingServer: false,
      timeout: 60_000,
      stdout: 'ignore',
      stderr: 'pipe',
    },
    {
      command: 'npm run dev',
      url: 'http://localhost:5173',
      reuseExistingServer: false,
      timeout: 60_000,
      stdout: 'ignore',
      stderr: 'pipe',
    },
  ],
});
