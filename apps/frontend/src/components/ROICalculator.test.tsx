import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { ROICalculator } from './ROICalculator';

describe('ROICalculator', () => {
  it('renders the calculator form', () => {
    render(<ROICalculator />);
    expect(screen.getByLabelText(/employees/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/avg hourly rate/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /calculate savings/i })).toBeInTheDocument();
  });

  it('calculates and displays savings', async () => {
    render(<ROICalculator />);
    fireEvent.change(screen.getByLabelText(/employees/i), { target: { value: '100' } });
    fireEvent.change(screen.getByLabelText(/avg hourly rate/i), { target: { value: '40' } });
    fireEvent.change(screen.getByLabelText(/hours spent weekly/i), { target: { value: '10' } });
    fireEvent.change(screen.getByLabelText(/automation potential/i), { target: { value: '50' } });
    fireEvent.click(screen.getByRole('button', { name: /calculate savings/i }));

    await waitFor(() => {
      expect(screen.getByText(/estimated annual savings/i)).toBeInTheDocument();
    });
  });

  it('shows validation error for invalid input', async () => {
    render(<ROICalculator />);
    fireEvent.change(screen.getByLabelText(/employees/i), { target: { value: '0' } });
    fireEvent.click(screen.getByRole('button', { name: /calculate savings/i }));

    await waitFor(() => {
      expect(screen.getByText(/>0/i)).toBeInTheDocument();
    });
  });
});
