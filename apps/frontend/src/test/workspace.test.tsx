import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { WorkspacePage } from '../pages/WorkspacePage';

function renderWorkspace() {
  return render(
    <MemoryRouter>
      <WorkspacePage />
    </MemoryRouter>
  );
}

describe('WorkspacePage', () => {
  beforeEach(() => {
    localStorage.setItem('auditiq-auth', JSON.stringify({ state: { token: 'test-token' } }));
    vi.restoreAllMocks();
  });

  it('lists workspaces from the API', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string) => {
        if (url.includes('/workspaces') && url.endsWith('/workspaces')) {
          return new Response(JSON.stringify([{ id: 'ws-1', name: 'Acme Ops', owner_id: 'u-1' }]), { status: 200 });
        }
        return new Response(JSON.stringify([]), { status: 200 });
      })
    );

    renderWorkspace();

    await waitFor(() => {
      expect(screen.getByText('Acme Ops')).toBeInTheDocument();
    });
  });

  it('creates a workspace via the form', async () => {
    const fetchMock = vi.fn(async (url: string, opts?: RequestInit) => {
      if (url.endsWith('/workspaces') && opts?.method === 'POST') {
        return new Response(JSON.stringify({ id: 'ws-2', name: 'New WS', owner_id: 'u-1' }), { status: 201 });
      }
      if (url.endsWith('/workspaces')) {
        return new Response(JSON.stringify([]), { status: 200 });
      }
      return new Response(JSON.stringify([]), { status: 200 });
    });
    vi.stubGlobal('fetch', fetchMock);

    renderWorkspace();

    const input = await screen.findByPlaceholderText('New workspace name');
    fireEvent.change(input, { target: { value: 'New WS' } });
    fireEvent.click(screen.getByText('Create'));

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        expect.stringContaining('/workspaces'),
        expect.objectContaining({ method: 'POST' })
      );
    });
  });
});
