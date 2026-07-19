import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { z } from 'zod';
import { Button } from '../components/Button';
import { useAuthStore } from '../store/authStore';
import { trackFunnelEvent } from '../lib/analytics';

const API_BASE = '/api/v1';

const registerSchema = z.object({
  email: z.string().email('Enter a valid email address.'),
  full_name: z.string().max(255).optional().or(z.literal('')),
  password: z
    .string()
    .min(8, 'Password must be at least 8 characters.')
    .max(128, 'Password is too long.'),
});

type RegisterInput = z.infer<typeof registerSchema>;

type Status = 'idle' | 'submitting' | 'success' | 'error';

export function RegisterPage() {
  const [form, setForm] = useState<RegisterInput>({ email: '', full_name: '', password: '' });
  const [errors, setErrors] = useState<Partial<Record<keyof RegisterInput, string>>>({});
  const [status, setStatus] = useState<Status>('idle');
  const [serverError, setServerError] = useState<string | null>(null);
  const navigate = useNavigate();
  const setToken = useAuthStore((state) => state.setToken);
  const [started, setStarted] = useState(false);

  function updateField<K extends keyof RegisterInput>(key: K, value: RegisterInput[K]) {
    if (!started) {
      setStarted(true);
      trackFunnelEvent({ event: 'registration_started' });
    }
    setForm((prev) => ({ ...prev, [key]: value }));
    setErrors((prev) => ({ ...prev, [key]: undefined }));
  }

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setServerError(null);

    const parsed = registerSchema.safeParse(form);
    if (!parsed.success) {
      const fieldErrors: Partial<Record<keyof RegisterInput, string>> = {};
      for (const issue of parsed.error.issues) {
        const key = issue.path[0] as keyof RegisterInput;
        if (!fieldErrors[key]) fieldErrors[key] = issue.message;
      }
      setErrors(fieldErrors);
      return;
    }

    setStatus('submitting');
    try {
      const response = await fetch(`${API_BASE}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: parsed.data.email,
          full_name: parsed.data.full_name || undefined,
          password: parsed.data.password,
        }),
      });

      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        setServerError(data.detail ?? 'Registration failed. Please try again.');
        setStatus('error');
        return;
      }

      const data = await response.json();
      setToken(data.access_token);
      trackFunnelEvent({ event: 'registration_completed' });
      setStatus('success');
      setTimeout(() => navigate('/onboarding'), 800);
    } catch {
      setServerError('Network error. Please check your connection.');
      setStatus('error');
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-md items-center justify-center px-6 py-16">
      <form
        onSubmit={handleSubmit}
        className="w-full rounded-2xl border border-slate-800 bg-slate-900/70 p-8 shadow-xl"
        noValidate
      >
        <h1 className="mb-2 text-2xl font-semibold text-slate-50">Create your account</h1>
        <p className="mb-6 text-sm text-slate-400">Start your AuditIQ transformation journey.</p>

        <label className="mb-4 block text-sm text-slate-300">
          Full name (optional)
          <input
            className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
            type="text"
            value={form.full_name ?? ''}
            onChange={(e) => updateField('full_name', e.target.value)}
            aria-invalid={Boolean(errors.full_name)}
          />
          {errors.full_name ? <span className="mt-1 block text-xs text-red-400">{errors.full_name}</span> : null}
        </label>

        <label className="mb-4 block text-sm text-slate-300">
          Email
          <input
            className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
            type="email"
            value={form.email}
            onChange={(e) => updateField('email', e.target.value)}
            aria-invalid={Boolean(errors.email)}
            required
          />
          {errors.email ? <span className="mt-1 block text-xs text-red-400">{errors.email}</span> : null}
        </label>

        <label className="mb-4 block text-sm text-slate-300">
          Password
          <input
            className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
            type="password"
            value={form.password}
            onChange={(e) => updateField('password', e.target.value)}
            aria-invalid={Boolean(errors.password)}
            required
          />
          {errors.password ? <span className="mt-1 block text-xs text-red-400">{errors.password}</span> : null}
        </label>

        {serverError ? <p className="mb-4 text-sm text-red-400">{serverError}</p> : null}
        {status === 'success' ? (
          <p className="mb-4 text-sm text-emerald-400">Account created! Redirecting…</p>
        ) : null}

        <Button type="submit" className="w-full" disabled={status === 'submitting'}>
          {status === 'submitting' ? 'Creating account…' : 'Create account'}
        </Button>

        <p className="mt-4 text-center text-sm text-slate-400">
          Already have an account?{' '}
          <Link to="/login" className="text-indigo-400 hover:text-indigo-300">
            Sign in
          </Link>
        </p>
      </form>
    </main>
  );
}
