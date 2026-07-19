import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { MemoryRouter } from 'react-router-dom';

import { ResetPasswordPage } from './ResetPasswordPage';

function renderPage(token = 'valid-token') {
  return render(
    <MemoryRouter initialEntries={[`/reset-password?token=${token}`]}>
      <ResetPasswordPage />
    </MemoryRouter>
  );
}

describe('ResetPasswordPage', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('renders the reset password form', () => {
    renderPage();
    expect(screen.getByText(/choose a new password/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/new password/i)).toBeInTheDocument();
  });

  it('shows validation error for short password', async () => {
    renderPage();
    fireEvent.change(screen.getByLabelText(/new password/i), { target: { value: '123' } });
    fireEvent.click(screen.getByRole('button', { name: /update password/i }));
    await waitFor(() => {
      expect(screen.getByText(/at least 8 characters/i)).toBeInTheDocument();
    });
  });

  it('shows error when token missing', async () => {
    renderPage('');
    fireEvent.change(screen.getByLabelText(/new password/i), { target: { value: 'Password123!' } });
    fireEvent.click(screen.getByRole('button', { name: /update password/i }));
    await waitFor(() => {
      expect(screen.getByText(/missing or invalid reset token/i)).toBeInTheDocument();
    });
  });

  it('shows success message after valid reset', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({ ok: true, json: async () => ({}) });
    renderPage();
    fireEvent.change(screen.getByLabelText(/new password/i), { target: { value: 'Password123!' } });
    fireEvent.click(screen.getByRole('button', { name: /update password/i }));
    await waitFor(() => {
      expect(screen.getByText(/password updated/i)).toBeInTheDocument();
    });
  });

  it('shows error on failed reset', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({ ok: false, json: async () => ({}) });
    renderPage();
    fireEvent.change(screen.getByLabelText(/new password/i), { target: { value: 'Password123!' } });
    fireEvent.click(screen.getByRole('button', { name: /update password/i }));
    await waitFor(() => {
      expect(screen.getByText(/invalid or has expired/i)).toBeInTheDocument();
    });
  });
});
