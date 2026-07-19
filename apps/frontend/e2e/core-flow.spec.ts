import { test, expect, type Page } from '@playwright/test';

/**
 * End-to-end coverage for the core AuditIQ product flow:
 * registration -> onboarding -> audit submission -> processing -> report viewing
 * -> PDF download -> billing/upgrade.
 *
 * The backend runs in AI mock mode (see playwright.config.ts), so no external
 * API keys are required and the audit completes deterministically.
 */

const TEST_PASSWORD = 'Password123!';

function uniqueEmail() {
  return `e2e-${Date.now()}-${Math.floor(Math.random() * 1_000_000)}@example.com`;
}

async function dismissTour(page: Page) {
  const dialog = page.locator('[role="dialog"][aria-label="Product walkthrough"]');
  const skip = dialog.getByRole('button', { name: /Skip/i }).first();

  try {
    if (await dialog.isVisible({ timeout: 1000 })) {
      await skip.click();
      await dialog.waitFor({ state: 'hidden', timeout: 4000 }).catch(() => {});
    }
  } catch {
    // Tour is not present or already dismissed; nothing to do.
  }
}

async function registerAndLogin(page: Page) {
  const email = uniqueEmail();
  await page.goto('/register');
  await dismissTour(page);
  await page.getByLabel(/Full name/i).fill('E2E Tester');
  await page.getByLabel(/Email/i).fill(email);
  await page.getByLabel(/Password/i).fill(TEST_PASSWORD);
  await page.getByRole('button', { name: /Create account|Continue/i }).click();
  // Registration redirects to onboarding.
  await page.waitForURL(/\/onboarding/, { timeout: 15000 });
}

async function completeOnboarding(page: Page) {
  await page.goto('/onboarding');
  await page.getByLabel(/Industry/i).selectOption('Finance').catch(() => {});
  await page.getByRole('button', { name: /Save|Continue|Finish|Complete/i }).first().click();
  // Onboarding may redirect to dashboard or stay; ensure we land somewhere valid.
  await page.waitForTimeout(500);
}

/**
 * Submit an audit through the wizard and wait for its report to become
 * available on the dashboard. We poll the dashboard for the "View report"
 * link rather than relying on the SSE "ready" banner, which is more robust
 * under load and avoids timing races with the event stream.
 */
async function createAuditAndWaitForReport(page: Page, objective: string, bottleneck: string) {
  await page.goto('/audit');
  await dismissTour(page);
  await expect(page.getByRole('heading', { name: /Start a new audit/i })).toBeVisible();
  await page.getByLabel(/Business objective/i).fill(objective);
  await page.getByRole('button', { name: /Next|Continue/i }).click();
  await page.getByLabel(/Primary bottleneck/i).fill(bottleneck);
  await page.getByRole('button', { name: /Next|Continue/i }).click();
  await page.getByRole('button', { name: /Next|Continue/i }).click(); // Context -> Files
  await page.getByRole('button', { name: /Submit audit/i }).click();

  // Processing screen appears.
  await expect(page).toHaveURL(/\/audit\/.*\/processing/);

  // Poll the dashboard for the completed report (up to 40s).
  await page.goto('/dashboard');
  await dismissTour(page);
  const reportLink = page.getByRole('link', { name: /View report/i }).first();
  await expect(reportLink).toBeVisible({ timeout: 40_000 });
  return reportLink;
}

test.describe('AuditIQ core flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => {
      window.localStorage.setItem('auditiq-tour-completed', 'true');
    });
  });

  test('registration, login, onboarding', async ({ page }) => {
    await registerAndLogin(page);
    await completeOnboarding(page);
    // After onboarding we should be able to reach the dashboard.
    await page.goto('/dashboard');
    await dismissTour(page);
    await expect(page.getByRole('heading', { name: /Your AuditIQ dashboard/i })).toBeVisible();
  });

  test('audit submission, processing, and report viewing', async ({ page }) => {
    await registerAndLogin(page);
    await completeOnboarding(page);

    const reportLink = await createAuditAndWaitForReport(
      page,
      'Reduce manual data entry across finance operations and speed up month-end close.',
      'Invoice reconciliation is fully manual and error-prone.',
    );
    await reportLink.click();

    await expect(page).toHaveURL(/\/reports\//);
    await expect(page.getByRole('heading', { name: /Strategy Report/i })).toBeVisible({
      timeout: 15_000,
    });
  });

  test('PDF download from report page', async ({ page }) => {
    await registerAndLogin(page);
    await completeOnboarding(page);

    const reportLink = await createAuditAndWaitForReport(
      page,
      'Automate customer support triage to reduce response times and manual routing.',
      'Support tickets are routed by hand and SLA breaches are common.',
    );
    await reportLink.click();
    await expect(page).toHaveURL(/\/reports\//);

    // Trigger PDF download.
    const downloadPromise = page.waitForEvent('download', { timeout: 20_000 });
    await page.getByRole('button', { name: /Download PDF/i }).click();
    const download = await downloadPromise;
    expect(download.suggestedFilename()).toMatch(/auditiq-report-.*\.pdf/);
  });

  test('billing plans and upgrade flow', async ({ page }) => {
    await registerAndLogin(page);
    await completeOnboarding(page);

    await page.goto('/billing');
    await dismissTour(page);
    await expect(page.getByRole('heading', { name: /billing|plans/i, exact: false })).toBeVisible();
    // Plans should be listed (Free / Pro / Enterprise).
    await expect(page.getByText(/Pro/i)).toBeVisible();
    await expect(page.getByText(/Enterprise/i)).toBeVisible();

    // Upgrade button should be present (Stripe checkout is mocked server-side).
    const upgrade = page.getByRole('button', { name: /Upgrade|Choose Pro|Subscribe/i }).first();
    await expect(upgrade).toBeVisible();
  });
});
