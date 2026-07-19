import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { z } from 'zod';
import { Button } from '../components/Button';
import { useAuthStore } from '../store/authStore';

const API_BASE = '/api/v1';

const schema = z.object({
  industry: z.string().max(255).optional(),
  business_type: z.string().max(255).optional(),
  employee_count: z.number().int().positive().optional().or(z.literal('')),
  revenue_range: z.string().max(255).optional(),
  country: z.string().max(255).optional(),
  website_url: z.string().max(255).optional(),
  description: z.string().optional(),
  pain_points: z.array(z.string()).optional(),
});

type OnboardingInput = z.infer<typeof schema>;

const INDUSTRIES = ['Retail', 'Healthcare', 'Finance', 'Manufacturing', 'Technology', 'Other'];
const SIZES = [
  { label: '1-10', value: 10 },
  { label: '11-50', value: 50 },
  { label: '51-200', value: 200 },
  { label: '201-1000', value: 1000 },
  { label: '1000+', value: 5000 },
];

export function OnboardingPage() {
  const [form, setForm] = useState<OnboardingInput>({
    industry: '',
    business_type: '',
    employee_count: '' as unknown as number,
    revenue_range: '',
    country: '',
    website_url: '',
    description: '',
    pain_points: [],
  });
  const [painPoint, setPainPoint] = useState('');
  const [status, setStatus] = useState<'idle' | 'submitting' | 'success' | 'error'>('idle');
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();
  const token = useAuthStore((state) => state.token);

  function update<K extends keyof OnboardingInput>(key: K, value: OnboardingInput[K]) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  function addPainPoint() {
    const trimmed = painPoint.trim();
    if (trimmed && !form.pain_points?.includes(trimmed)) {
      update('pain_points', [...(form.pain_points ?? []), trimmed]);
      setPainPoint('');
    }
  }

  function removePainPoint(point: string) {
    update('pain_points', (form.pain_points ?? []).filter((p) => p !== point));
  }

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setError(null);

    const parsed = schema.safeParse(form);
    if (!parsed.success) {
      setError('Please check your entries and try again.');
      return;
    }

    setStatus('submitting');
    try {
      const response = await fetch(`${API_BASE}/onboarding?token=${token ?? ''}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          industry: parsed.data.industry || undefined,
          business_type: parsed.data.business_type || undefined,
          employee_count: parsed.data.employee_count || undefined,
          revenue_range: parsed.data.revenue_range || undefined,
          country: parsed.data.country || undefined,
          website_url: parsed.data.website_url || undefined,
          description: parsed.data.description || undefined,
          pain_points: parsed.data.pain_points,
        }),
      });

      if (!response.ok) {
        setError('Unable to save onboarding data. Please try again.');
        setStatus('error');
        return;
      }

      setStatus('success');
      setTimeout(() => navigate('/dashboard'), 800);
    } catch {
      setError('Network error. Please check your connection.');
      setStatus('error');
    }
  }

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-8 shadow-xl">
        <h1 className="mb-2 text-2xl font-semibold text-slate-50">Tell us about your business</h1>
        <p className="mb-6 text-sm text-slate-400">This onboarding flow will power the first audit experience.</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <label className="block text-sm text-slate-300">
            Industry
            <select
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={form.industry ?? ''}
              onChange={(e) => update('industry', e.target.value)}
            >
              <option value="">Select an industry…</option>
              {INDUSTRIES.map((i) => (
                <option key={i} value={i}>{i}</option>
              ))}
            </select>
          </label>

          <label className="block text-sm text-slate-300">
            Company size
            <select
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={form.employee_count ?? ''}
              onChange={(e) => update('employee_count', e.target.value ? Number(e.target.value) : ('' as unknown as number))}
            >
              <option value="">Select a size…</option>
              {SIZES.map((s) => (
                <option key={s.value} value={s.value}>{s.label}</option>
              ))}
            </select>
          </label>

          <label className="block text-sm text-slate-300">
            Business type
            <input
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={form.business_type ?? ''}
              onChange={(e) => update('business_type', e.target.value)}
              placeholder="e.g. E-commerce, SaaS, Agency"
            />
          </label>

          <label className="block text-sm text-slate-300">
            Country
            <input
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={form.country ?? ''}
              onChange={(e) => update('country', e.target.value)}
            />
          </label>

          <label className="block text-sm text-slate-300">
            Website
            <input
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={form.website_url ?? ''}
              onChange={(e) => update('website_url', e.target.value)}
              placeholder="https://example.com"
            />
          </label>

          <label className="block text-sm text-slate-300">
            Pain points
            <div className="mt-2 flex gap-2">
              <input
                className="flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
                value={painPoint}
                onChange={(e) => setPainPoint(e.target.value)}
                placeholder="Add a challenge your business faces"
                onKeyDown={(e) => {
                  if (e.key === 'Enter') {
                    e.preventDefault();
                    addPainPoint();
                  }
                }}
              />
              <Button type="button" variant="secondary" onClick={addPainPoint}>Add</Button>
            </div>
            {form.pain_points && form.pain_points.length > 0 ? (
              <ul className="mt-2 flex flex-wrap gap-2">
                {form.pain_points.map((p) => (
                  <li key={p} className="rounded-full bg-slate-800 px-3 py-1 text-xs text-slate-200">
                    {p}{' '}
                    <button type="button" className="text-red-400" onClick={() => removePainPoint(p)}>×</button>
                  </li>
                ))}
              </ul>
            ) : null}
          </label>

          <label className="block text-sm text-slate-300">
            Description
            <textarea
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={form.description ?? ''}
              onChange={(e) => update('description', e.target.value)}
              rows={3}
            />
          </label>

          {error ? <p className="text-sm text-red-400">{error}</p> : null}
          {status === 'success' ? (
            <p className="text-sm text-emerald-400">Onboarding saved! Redirecting…</p>
          ) : null}

          <Button type="submit" className="w-full" disabled={status === 'submitting'}>
            {status === 'submitting' ? 'Saving…' : 'Complete onboarding'}
          </Button>
        </form>
      </section>
    </main>
  );
}
