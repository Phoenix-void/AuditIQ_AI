import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, expect, it, beforeEach, vi } from 'vitest';

import { GuidedTour } from './GuidedTour';

describe('GuidedTour', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  it('shows tour on first visit', () => {
    render(<GuidedTour />);
    expect(screen.getByRole('dialog', { name: /product walkthrough/i })).toBeInTheDocument();
    expect(screen.getByText(/welcome to auditiq/i)).toBeInTheDocument();
  });

  it('does not show tour if already completed', () => {
    localStorage.setItem('auditiq-tour-completed', 'true');
    render(<GuidedTour />);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('advances through steps and finishes', async () => {
    render(<GuidedTour />);
    fireEvent.click(screen.getByRole('button', { name: /next/i }));
    await waitFor(() => {
      expect(screen.getByText(/your dashboard/i)).toBeInTheDocument();
    });
    fireEvent.click(screen.getByRole('button', { name: /next/i }));
    fireEvent.click(screen.getByRole('button', { name: /next/i }));
    fireEvent.click(screen.getByRole('button', { name: /finish/i }));
    await waitFor(() => {
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });
    expect(localStorage.getItem('auditiq-tour-completed')).toBe('true');
  });

  it('can skip the tour', async () => {
    render(<GuidedTour />);
    fireEvent.click(screen.getByRole('button', { name: /skip/i }));
    await waitFor(() => {
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });
    expect(localStorage.getItem('auditiq-tour-completed')).toBe('true');
  });
});
