const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  page.on('console', msg => console.log('console:', msg.type(), msg.text()));
  page.on('pageerror', err => console.log('pageerror:', err.message));
  page.on('requestfailed', req => console.log('requestfailed:', req.url(), req.failure()?.errorText));
  await page.goto('http://localhost:5173/register');
  await page.getByLabel(/Full name/i).fill('Debug User');
  await page.getByLabel(/Email/i).fill('debug-ui-' + Date.now() + '@example.com');
  await page.getByLabel(/Password/i).fill('Password123!');
  await page.getByRole('button', { name: /Create account|Continue/i }).click();
  await page.waitForTimeout(3000);
  console.log('url after 3s:', page.url());
  console.log('body snippet:', await page.locator('body').textContent());
  await browser.close();
})();
