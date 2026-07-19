import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { z } from 'zod';
import { Button } from '../components/Button';
import { FileDropzone } from '../components/FileDropzone';
import { useAuthStore } from '../store/authStore';

const API_BASE = '/api/v1';

const step1Schema = z.object({
  business_objective: z.string().min(10, 'Describe your objective in at least 10 characters.').max(2000),
});

const step2Schema = z.object({
  primary_bottleneck: z.string().min(5, 'Describe the bottleneck in at least 5 characters.').max(1000),
});

const step3Schema = z.object({
  industry: z.string().max(255).optional().or(z.literal('')),
  tools_used: z.array(z.string()).optional(),
});

type FormState = {
  business_objective: string;
  primary_bottleneck: string;
  industry: string;
  tools_used: string[];
};

const STEPS = ['Objective', 'Bottleneck', 'Context', 'Files'] as const;

export function AuditPage() {
  const [step, setStep] = useState(0);
  const [form, setForm] = useState<FormState>({
    business_objective: '',
    primary_bottleneck: '',
    industry: '',
    tools_used: [],
  });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [status, setStatus] = useState<'idle' | 'submitting' | 'success' | 'error'>('idle');
  const [serverError, setServerError] = useState<string | null>(null);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const navigate = useNavigate();
  const token = useAuthStore((s) => s.token);

  function update<K extends keyof FormState>(key: K, value: FormState[K]) {
    setForm((prev) => ({ ...prev, [key]: value }));
    setErrors((prev) => ({ ...prev, [key]: '' }));
  }

  function toggleTool(tool: string) {
    setForm((prev) => ({
      ...prev,
      tools_used: prev.tools_used.includes(tool)
        ? prev.tools_used.filter((t) => t !== tool)
        : [...prev.tools_used, tool],
    }));
  }

  function validateStep(): boolean {
    const schema = step === 0 ? step1Schema : step === 1 ? step2Schema : step3Schema;
    const subset = step === 0
      ? { business_objective: form.business_objective }
      : step === 1
        ? { primary_bottleneck: form.primary_bottleneck }
        : { industry: form.industry, tools_used: form.tools_used };
    const parsed = schema.safeParse(subset);
    if (!parsed.success) {
      const fieldErrors: Record<string, string> = {};
      for (const issue of parsed.error.issues) {
        const key = issue.path[0] as string;
        if (!fieldErrors[key]) fieldErrors[key] = issue.message;
      }
      setErrors(fieldErrors);
      return false;
    }
    setErrors({});
    return true;
  }

  function next() {
    if (validateStep()) setStep((s) => Math.min(STEPS.length - 1, s + 1));
  }

  function back() {
    setStep((s) => Math.max(0, s - 1));
  }

  async function submit() {
    setServerError(null);
    setStatus('submitting');
    try {
      // 1. Create the audit
      const createResponse = await fetch(`${API_BASE}/audits`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          business_objective: form.business_objective,
          primary_bottleneck: form.primary_bottleneck,
          industry: form.industry || undefined,
          tools_used: form.tools_used,
          status: 'draft',
        }),
      });
      if (!createResponse.ok) {
        const data = await createResponse.json().catch(() => ({}));
        setServerError(data.detail ?? 'Failed to create audit.');
        setStatus('error');
        return;
      }
      const audit = await createResponse.json();

      // 2. Upload any selected files
      for (const file of selectedFiles) {
        const fd = new FormData();
        fd.append('file', file);
        await fetch(`${API_BASE}/audits/${audit.id}/files`, {
          method: 'POST',
          headers: token ? { Authorization: `Bearer ${token}` } : {},
          body: fd,
        }).catch(() => undefined); // file upload failures shouldn't block audit creation
      }

      // 3. Trigger processing and navigate to the processing screen
      await fetch(`${API_BASE}/audits/${audit.id}/process`, {
        method: 'POST',
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      }).catch(() => undefined);

      setStatus('success');
      setTimeout(() => navigate(`/audit/${audit.id}/processing`), 600);
    } catch {
      setServerError('Network error. Please check your connection.');
      setStatus('error');
    }
  }

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-8 shadow-xl">
        <h1 className="text-2xl font-semibold text-slate-50">Start a new audit</h1>
        <p className="mt-2 text-sm text-slate-400">
          Capture the business context, upload files, and generate your first strategy report.
        </p>

        {/* Step indicator */}
        <div className="mt-6 flex gap-2">
          {STEPS.map((label, i) => (
            <div
              key={label}
              className={`flex-1 rounded-full px-3 py-1 text-center text-xs ${
                i === step ? 'bg-indigo-500 text-white' : i < step ? 'bg-indigo-500/30 text-indigo-200' : 'bg-slate-800 text-slate-400'
              }`}
            >
              {i + 1}. {label}
            </div>
          ))}
        </div>

        <div className="mt-8 space-y-4">
          {step === 0 && (
            <label className="block text-sm text-slate-300">
              Business objective
              <textarea
                className="mt-2 min-h-28 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
                value={form.business_objective}
                onChange={(e) => update('business_objective', e.target.value)}
                aria-invalid={Boolean(errors.business_objective)}
              />
              {errors.business_objective ? (
                <span className="mt-1 block text-xs text-red-400">{errors.business_objective}</span>
              ) : null}
            </label>
          )}

          {step === 1 && (
            <label className="block text-sm text-slate-300">
              Primary bottleneck
              <input
                className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
                value={form.primary_bottleneck}
                onChange={(e) => update('primary_bottleneck', e.target.value)}
                aria-invalid={Boolean(errors.primary_bottleneck)}
              />
              {errors.primary_bottleneck ? (
                <span className="mt-1 block text-xs text-red-400">{errors.primary_bottleneck}</span>
              ) : null}
            </label>
          )}

          {step === 2 && (
            <div className="space-y-4">
              <label className="block text-sm text-slate-300">
                Industry
                <input
                  className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
                  value={form.industry}
                  onChange={(e) => update('industry', e.target.value)}
                />
              </label>
              <fieldset>
                <legend className="text-sm text-slate-300">Tools currently used</legend>
                <div className="mt-2 flex flex-wrap gap-2">
                  {['Excel', 'QuickBooks', 'Salesforce', 'Slack', 'SAP', 'Other'].map((tool) => (
                    <button
                      key={tool}
                      type="button"
                      onClick={() => toggleTool(tool)}
                      className={`rounded-full border px-3 py-1 text-xs ${
                        form.tools_used.includes(tool)
                          ? 'border-indigo-500 bg-indigo-500/20 text-indigo-200'
                          : 'border-slate-700 text-slate-400'
                      }`}
                    >
                      {tool}
                    </button>
                  ))}
                </div>
              </fieldset>
            </div>
          )}

          {step === 3 && (
            <div>
              <p className="mb-3 text-sm text-slate-400">
                Upload supporting documents to enrich your audit (optional).
              </p>
              <FileDropzone
                onFilesSelected={(files) => setSelectedFiles((prev) => [...prev, ...files])}
                uploadedFiles={selectedFiles.map((f) => ({ name: f.name, size: f.size, type: f.type }))}
              />
            </div>
          )}
        </div>

        {serverError ? <p className="mt-4 text-sm text-red-400">{serverError}</p> : null}

        <div className="mt-6 flex items-center justify-between gap-3">
          <div>
            {step > 0 ? (
              <Button variant="secondary" onClick={back}>
                Back
              </Button>
            ) : null}
          </div>
          <div className="flex gap-3">
            <Button variant="secondary" onClick={() => submit()} disabled={status === 'submitting'}>
              Save draft
            </Button>
            {step < STEPS.length - 1 ? (
              <Button onClick={next}>Next</Button>
            ) : (
              <Button onClick={() => submit()} disabled={status === 'submitting'}>
                {status === 'submitting' ? 'Submitting…' : 'Submit audit'}
              </Button>
            )}
          </div>
        </div>
      </section>
    </main>
  );
}
