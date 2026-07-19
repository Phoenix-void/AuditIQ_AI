import { render, screen, waitFor } from '@testing-library/react';
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { MemoryRouter, Route, Routes } from 'react-router-dom';

import { AuditProcessingPage } from './AuditProcessingPage';
import { useAuthStore } from '../store/authStore';

function renderPage(auditId = 'abc123') {
  return render(
    <MemoryRouter initialEntries={[`/audit/${auditId}/processing`]}>
      <Routes>
        <Route path="/audit/:auditId/processing" element={<AuditProcessingPage />} />
      </Routes>
    </MemoryRouter>
  );
}

describe('AuditProcessingPage', () => {
  beforeEach(() => {
    useAuthStore.setState({ token: 'fake-token' });
    vi.restoreAllMocks();
    // jsdom has no EventSource; provide a no-op stub
    class StubEventSource {
      onmessage: ((ev: { data: string }) => void) | null = null;
      onerror: (() => void) | null = null;
      constructor(_url: string) {}
      close() {}
    }
    vi.stubGlobal('EventSource', StubEventSource as unknown as typeof EventSource);
  });

  it('renders processing stages', () => {
    renderPage();
    expect(screen.getByText('Generating your audit')).toBeInTheDocument();
    expect(screen.getByText('Validating intake')).toBeInTheDocument();
    expect(screen.getByText('Finalizing report')).toBeInTheDocument();
  });

  it('shows completed state when SSE reports done', async () => {
    // Mock EventSource to immediately emit a "done" event
    class FakeEventSource {
      onmessage: ((ev: { data: string }) => void) | null = null;
      onerror: (() => void) | null = null;
      constructor(_url: string) {
        setTimeout(() => {
          this.onmessage?.({ data: JSON.stringify({ event: 'done', status: 'completed' }) });
        }, 10);
      }
      close() {}
    }
    vi.stubGlobal('EventSource', FakeEventSource as unknown as typeof EventSource);

    renderPage();

    await waitFor(() => {
      expect(screen.getByText(/your audit is ready/i)).toBeInTheDocument();
    });
  });
});
