import { render, screen, waitFor, within } from '@testing-library/react';
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { MemoryRouter } from 'react-router-dom';

import { DashboardPage } from './DashboardPage';

const summaryResponse = {
  completed_audits: 2,
  draft_audits: 1,
  total_audits: 3,
  estimated_savings: 24000,
  plan_status: 'pro',
  audit_quota: 25,
  audits_used: 3,
};

const auditListResponse = {
  items: [
    { id: 'aaaaaaaa-0000-0000-0000-000000000001', business_id: 'b1', status: 'completed', created_at: '2026-01-01T00:00:00Z', updated_at: '2026-01-02T00:00:00Z' },
    { id: 'bbbbbbbb-0000-0000-0000-000000000002', business_id: 'b2', status: 'draft', created_at: '2026-01-03T00:00:00Z', updated_at: '2026-01-04T00:00:00Z' },
  ],
  total: 2,
  page: 1,
  page_size: 10,
  total_pages: 1,
};

function renderPage() {
  return render(
    <MemoryRouter>
      <DashboardPage />
    </MemoryRouter>
  );
}

describe('DashboardPage', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
  });

  it('renders loading skeletons then KPI cards from API', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce({ ok: true, json: async () => summaryResponse })
      .mockResolvedValueOnce({ ok: true, json: async () => auditListResponse });
    vi.stubGlobal('fetch', fetchMock);

    renderPage();

    await waitFor(() => {
      expect(screen.getByText('Completed audits')).toBeInTheDocument();
    });
    expect(screen.getByText('2')).toBeInTheDocument();
    expect(screen.getByText('$24,000')).toBeInTheDocument();
  });

  it('shows empty state when no audits exist', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce({ ok: true, json: async () => ({ ...summaryResponse, total_audits: 0, completed_audits: 0, draft_audits: 0 }) })
      .mockResolvedValueOnce({ ok: true, json: async () => ({ items: [], total: 0, page: 1, page_size: 10, total_pages: 1 }) });
    vi.stubGlobal('fetch', fetchMock);

    renderPage();

    await waitFor(() => {
      expect(screen.getByText(/no audits yet/i)).toBeInTheDocument();
    });
  });

  it('renders audit table rows with status badges', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce({ ok: true, json: async () => summaryResponse })
      .mockResolvedValueOnce({ ok: true, json: async () => auditListResponse });
    vi.stubGlobal('fetch', fetchMock);

    renderPage();

    await waitFor(() => {
      expect(screen.getByText('Your audits')).toBeInTheDocument();
    });
    const table = screen.getByRole('table');
    expect(within(table).getAllByRole('row')).toHaveLength(3); // header + 2 rows
    // Status badges appear inside the table only
    expect(within(table).getAllByText('Completed')).toHaveLength(1);
    expect(within(table).getAllByText('Draft')).toHaveLength(1);
  });

  it('shows error state and retry when API fails', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce({ ok: false, json: async () => ({}) })
      .mockResolvedValueOnce({ ok: false, json: async () => ({}) });
    vi.stubGlobal('fetch', fetchMock);

    renderPage();

    await waitFor(() => {
      expect(screen.getByText(/could not load audits/i)).toBeInTheDocument();
    });
  });
});
