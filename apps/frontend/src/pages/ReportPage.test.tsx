import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { MemoryRouter, Route, Routes } from 'react-router-dom';

import { ReportPage } from './ReportPage';
import { useAuthStore } from '../store/authStore';

const reportData = {
  id: 'r1',
  audit_id: 'a1',
  version: 1,
  ai_readiness_score: 72,
  executive_summary: { summary: 'Automate reconciliation to save time.' },
  recommendations: { opportunities: ['RPA for invoices', 'Auto-categorization'] },
  roi: { low: 30000, high: 80000 },
  roadmap: {
    '30_days': ['Map process'],
    '90_days': ['Pilot'],
    '180_days': ['Scale'],
    '360_days': ['Optimize'],
  },
  hitl_approved: false,
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-02T00:00:00Z',
};

function renderPage(reportId = 'r1') {
  return render(
    <MemoryRouter initialEntries={[`/reports/${reportId}`]}>
      <Routes>
        <Route path="/reports/:reportId" element={<ReportPage />} />
      </Routes>
    </MemoryRouter>
  );
}

describe('ReportPage', () => {
  beforeEach(() => {
    useAuthStore.setState({ token: 'fake-token' });
    vi.restoreAllMocks();
  });

  it('renders loading then report summary', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => reportData });
    vi.stubGlobal('fetch', fetchMock);

    renderPage();

    await waitFor(() => {
      expect(screen.getByText('Strategy Report')).toBeInTheDocument();
    });
    expect(screen.getByText(/automate reconciliation/i)).toBeInTheDocument();
    expect(screen.getByText('72/100')).toBeInTheDocument();
  });

  it('shows pending approval and approves on click', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce({ ok: true, json: async () => reportData })
      .mockResolvedValueOnce({ ok: true, json: async () => ({ ...reportData, hitl_approved: true }) });
    vi.stubGlobal('fetch', fetchMock);

    renderPage();

    await waitFor(() => {
      expect(screen.getByText(/pending approval/i)).toBeInTheDocument();
    });
    fireEvent.click(screen.getByRole('button', { name: /approve/i }));
    await waitFor(() => {
      expect(screen.getByText(/consultant approved/i)).toBeInTheDocument();
    });
  });

  it('switches tabs to roadmap', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => reportData });
    vi.stubGlobal('fetch', fetchMock);

    renderPage();

    await waitFor(() => {
      expect(screen.getByText('Strategy Report')).toBeInTheDocument();
    });
    fireEvent.click(screen.getByRole('button', { name: /implementation roadmap/i }));
    expect(screen.getByText('30-days plan')).toBeInTheDocument();
    expect(screen.getByText('360-days plan')).toBeInTheDocument();
  });
});
