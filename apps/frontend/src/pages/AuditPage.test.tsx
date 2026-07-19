import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { MemoryRouter } from 'react-router-dom';

import { AuditPage } from './AuditPage';
import { useAuthStore } from '../store/authStore';

function renderPage() {
  return render(
    <MemoryRouter>
      <AuditPage />
    </MemoryRouter>
  );
}

describe('AuditPage intake wizard', () => {
  beforeEach(() => {
    useAuthStore.setState({ token: 'fake-token' });
    vi.restoreAllMocks();
    if ('sendBeacon' in navigator) {
      vi.spyOn(navigator, 'sendBeacon').mockImplementation(() => true);
    }
  });

  it('renders the first step', () => {
    renderPage();
    expect(screen.getByText('1. Objective')).toBeInTheDocument();
    expect(screen.getByLabelText(/business objective/i)).toBeInTheDocument();
  });

  it('blocks advancing with invalid step 1 input', () => {
    renderPage();
    fireEvent.click(screen.getByRole('button', { name: /next/i }));
    expect(screen.getByText(/at least 10 characters/i)).toBeInTheDocument();
    // Still on step 1
    expect(screen.getByLabelText(/business objective/i)).toBeInTheDocument();
  });

  it('advances through steps with valid input', () => {
    renderPage();
    fireEvent.change(screen.getByLabelText(/business objective/i), {
      target: { value: 'Reduce manual data entry in finance operations.' },
    });
    fireEvent.click(screen.getByRole('button', { name: /next/i }));
    expect(screen.getByText('2. Bottleneck')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText(/primary bottleneck/i), {
      target: { value: 'Invoice reconciliation is manual.' },
    });
    fireEvent.click(screen.getByRole('button', { name: /next/i }));
    expect(screen.getByText('3. Context')).toBeInTheDocument();
  });

  it('submits a draft audit to the API', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ id: 'a1', business_id: 'b1', status: 'draft', created_at: '', updated_at: '' }),
    });
    vi.stubGlobal('fetch', fetchMock);

    renderPage();
    fireEvent.change(screen.getByLabelText(/business objective/i), {
      target: { value: 'Reduce manual data entry in finance operations.' },
    });
    fireEvent.click(screen.getByRole('button', { name: /next/i }));
    fireEvent.change(screen.getByLabelText(/primary bottleneck/i), {
      target: { value: 'Invoice reconciliation is manual.' },
    });
    fireEvent.click(screen.getByRole('button', { name: /next/i }));
    fireEvent.click(screen.getByRole('button', { name: /save draft/i }));

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        expect.stringContaining('/audits'),
        expect.objectContaining({ method: 'POST' })
      );
    });
    const [, init] = fetchMock.mock.calls[0];
    const body = JSON.parse(init.body);
    expect(body.status).toBe('draft');
    expect(body.business_objective).toContain('Reduce manual');
  });
});
