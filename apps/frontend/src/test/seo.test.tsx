import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

describe('SEO metadata', () => {
  const html = readFileSync(join(process.cwd(), 'index.html'), 'utf-8');

  it('includes meta description', () => {
    expect(html).toMatch(/name="description"/);
  });

  it('includes Open Graph tags', () => {
    expect(html).toMatch(/property="og:title"/);
    expect(html).toMatch(/property="og:description"/);
    expect(html).toMatch(/property="og:image"/);
  });

  it('includes Twitter card tags', () => {
    expect(html).toMatch(/name="twitter:card"/);
  });

  it('includes canonical link', () => {
    expect(html).toMatch(/rel="canonical"/);
  });

  it('includes robots directive', () => {
    expect(html).toMatch(/name="robots"/);
  });
});
