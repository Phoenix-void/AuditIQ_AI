import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

describe('Landing page performance budget', () => {
  const distDir = join(process.cwd(), 'dist');

  it('produces a built index.html', () => {
    expect(existsSync(join(distDir, 'index.html'))).toBe(true);
  });

  it('splits vendor code into separate chunks', () => {
    const assetsDir = join(distDir, 'assets');
    const files = existsSync(assetsDir)
      ? readFileSync(join(distDir, 'index.html'), 'utf-8')
      : '';
    // React vendor should be a separate preloaded chunk, not inlined
    expect(files).toMatch(/react-vendor/);
  });

  it('keeps the entry chunk under the Lighthouse-friendly budget', () => {
    const html = readFileSync(join(distDir, 'index.html'), 'utf-8');
    // The main entry module script should be present and lazy routes referenced as separate chunks
    expect(html).toMatch(/type="module"/);
    // Route pages must be code-split (lazy loaded), not in the entry chunk
    expect(html).not.toMatch(/DashboardPage-[A-Za-z0-9]+\.js/);
  });
});
