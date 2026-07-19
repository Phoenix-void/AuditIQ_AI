import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { Testimonials } from './Testimonials';

describe('Testimonials', () => {
  it('renders the section heading', () => {
    render(<Testimonials />);
    expect(screen.getByRole('heading', { name: /trusted by growing teams/i })).toBeInTheDocument();
  });

  it('renders all three testimonials', () => {
    render(<Testimonials />);
    expect(screen.getByText(/maria gonzalez/i)).toBeInTheDocument();
    expect(screen.getByText(/james patel/i)).toBeInTheDocument();
    expect(screen.getByText(/sofia lindqvist/i)).toBeInTheDocument();
  });

  it('renders company names', () => {
    render(<Testimonials />);
    expect(screen.getByText(/brightline retail/i)).toBeInTheDocument();
    expect(screen.getByText(/northwind logistics/i)).toBeInTheDocument();
    expect(screen.getByText(/helix health/i)).toBeInTheDocument();
  });
});
