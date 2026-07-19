import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { BillingPage } from '../pages/BillingPage';

function renderBilling() {
  return render(
    <MemoryRouter>
      <BillingPage />
    </MemoryRouter>
  );
}

describe('BillingPage', () => {
  beforeEach(() => {
    localStorage.setItem(
      'auditiq-auth',
      JSON.stringify({ state: { token: 'test-token' } })
    );
    vi.restoreAllMocks();
  });

  it('renders plan tiers from the API', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string) => {
        if (url.includes('/billing/plans')) {
          return new Response(
            JSON.stringify({ plans: [{ tier: 'free' }, { tier: 'pro' }, { tier: 'enterprise' }] }),
            { status: 200 }
          );
        }
        return new Response(
          JSON.stringify({ plan_tier: 'free', status: 'none', current_period_end: null, entitlements: {} }),
          { status: 200 }
        );
      })
    );

    renderBilling();

    await waitFor(() => {
      expect(screen.getByText('$0')).toBeInTheDocument();
      expect(screen.getByText('$49')).toBeInTheDocument();
      expect(screen.getByText('Custom')).toBeInTheDocument();
    });
  });

  it('shows current plan badge', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string) => {
        if (url.includes('/billing/plans')) {
          return new Response(
            JSON.stringify({ plans: [{ tier: 'free' }, { tier: 'pro' }, { tier: 'enterprise' }] }),
            { status: 200 }
          );
        }
        return new Response(
          JSON.stringify({ plan_tier: 'pro', status: 'active', current_period_end: null, entitlements: {} }),
          { status: 200 }
        );
      })
    );

    renderBilling();

    await waitFor(() => {
      expect(screen.getByText('Current plan')).toBeInTheDocument();
    });
  });
});
