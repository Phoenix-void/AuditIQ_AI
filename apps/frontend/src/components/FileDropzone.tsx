import { useRef, useState } from 'react';

const ALLOWED_EXTENSIONS = ['pdf', 'docx', 'xlsx', 'png', 'jpeg', 'jpg', 'txt'];
const MAX_SIZE_MB = 20;
const MAX_SIZE_BYTES = MAX_SIZE_MB * 1024 * 1024;

export type UploadedFileInfo = {
  name: string;
  size: number;
  type: string;
};

type FileDropzoneProps = {
  onFilesSelected: (files: File[]) => void;
  uploadedFiles?: UploadedFileInfo[];
  disabled?: boolean;
};

export function FileDropzone({ onFilesSelected, uploadedFiles = [], disabled = false }: FileDropzoneProps) {
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  function validate(files: FileList | null): File[] {
    if (!files) return [];
    const valid: File[] = [];
    for (const file of Array.from(files)) {
      const ext = file.name.split('.').pop()?.toLowerCase() ?? '';
      if (!ALLOWED_EXTENSIONS.includes(ext)) {
        setError(`Unsupported file type: ${file.name}`);
        continue;
      }
      if (file.size > MAX_SIZE_BYTES) {
        setError(`File too large (max ${MAX_SIZE_MB} MB): ${file.name}`);
        continue;
      }
      valid.push(file);
    }
    if (valid.length > 0) setError(null);
    return valid;
  }

  function handleFiles(files: FileList | null) {
    const valid = validate(files);
    if (valid.length > 0) onFilesSelected(valid);
  }

  return (
    <div className="space-y-3">
      <div
        role="button"
        tabIndex={0}
        aria-label="Upload files"
        onClick={() => !disabled && inputRef.current?.click()}
        onKeyDown={(e) => {
          if ((e.key === 'Enter' || e.key === ' ') && !disabled) inputRef.current?.click();
        }}
        onDragOver={(e) => {
          e.preventDefault();
          if (!disabled) setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragActive(false);
          if (!disabled) handleFiles(e.dataTransfer.files);
        }}
        className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 text-center transition-colors ${
          dragActive ? 'border-indigo-500 bg-indigo-500/10' : 'border-slate-700 bg-slate-950'
        } ${disabled ? 'cursor-not-allowed opacity-50' : ''}`}
      >
        <p className="text-sm text-slate-300">Drag &amp; drop files here, or click to browse</p>
        <p className="mt-1 text-xs text-slate-500">
          PDF, DOCX, XLSX, PNG, JPEG, TXT — up to {MAX_SIZE_MB} MB each
        </p>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept=".pdf,.docx,.xlsx,.png,.jpeg,.jpg,.txt"
          className="hidden"
          disabled={disabled}
          onChange={(e) => handleFiles(e.target.files)}
        />
      </div>

      {error ? <p className="text-xs text-red-400">{error}</p> : null}

      {uploadedFiles.length > 0 ? (
        <ul className="space-y-1">
          {uploadedFiles.map((f) => (
            <li key={f.name} className="flex items-center justify-between rounded-lg bg-slate-900/60 px-3 py-2 text-sm text-slate-200">
              <span className="truncate">{f.name}</span>
              <span className="ml-2 shrink-0 text-xs text-slate-500">
                {(f.size / 1024 / 1024).toFixed(2)} MB
              </span>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}
