import { render, screen, fireEvent } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { FileDropzone } from './FileDropzone';

describe('FileDropzone', () => {
  it('renders the dropzone with accepted formats', () => {
    render(<FileDropzone onFilesSelected={() => {}} />);
    expect(screen.getByLabelText(/upload files/i)).toBeInTheDocument();
    expect(screen.getByText(/pdf, docx, xlsx/i)).toBeInTheDocument();
  });

  it('accepts a valid file and calls onFilesSelected', () => {
    const onFilesSelected = vi.fn();
    render(<FileDropzone onFilesSelected={onFilesSelected} />);

    const input = screen.getByLabelText(/upload files/i).querySelector('input')!;
    const file = new File([new ArrayBuffer(1024)], 'doc.pdf', { type: 'application/pdf' });
    fireEvent.change(input, { target: { files: [file] } });

    expect(onFilesSelected).toHaveBeenCalledWith([file]);
  });

  it('rejects unsupported file types with an error message', () => {
    const onFilesSelected = vi.fn();
    render(<FileDropzone onFilesSelected={onFilesSelected} />);

    const input = screen.getByLabelText(/upload files/i).querySelector('input')!;
    const file = new File([new ArrayBuffer(1024)], 'malware.exe', { type: 'application/x-msdownload' });
    fireEvent.change(input, { target: { files: [file] } });

    expect(onFilesSelected).not.toHaveBeenCalled();
    expect(screen.getByText(/unsupported file type/i)).toBeInTheDocument();
  });

  it('rejects oversized files', () => {
    const onFilesSelected = vi.fn();
    render(<FileDropzone onFilesSelected={onFilesSelected} />);

    const input = screen.getByLabelText(/upload files/i).querySelector('input')!;
    const big = new File([new ArrayBuffer(21 * 1024 * 1024)], 'big.pdf', { type: 'application/pdf' });
    fireEvent.change(input, { target: { files: [big] } });

    expect(onFilesSelected).not.toHaveBeenCalled();
    expect(screen.getByText(/file too large/i)).toBeInTheDocument();
  });
});
