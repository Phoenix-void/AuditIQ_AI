import { useState } from 'react';
import { Link, useSearchParams, useNavigate } from 'react-router-dom';
import { z } from 'zod';
import { Button } from '../components/Button';

const API_BASE = '/api/v1';

const schema = z.object({
  new_password: z.string().min(8, 'Password must be at least 8 characters.').max(128),
});

type Status = 'idle' | 'submitting' | 'success' | 'error';

export function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const token = searchParams.get('token') ?? '';

  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<Status>('idle');

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setError(null);

    if (!token) {
      setError('Missing or invalid reset token.');
      setStatus('error');
      return;
    }

    const parsed = schema.safeParse({ new_password: password });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? 'Invalid password.');
      return;
    }

    setStatus('submitting');
    try {
      const response = await fetch(`${API_BASE}/auth/reset-password`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token, new_password: parsed.data.new_password }),
      });
      if (!response.ok) {
        setError('This reset link is invalid or has expired.');
        setStatus('error');
        return;
      }
      setStatus('success');
      setTimeout(() => navigate('/login'), 1500);
    } catch {
      setError('Network error. Please check your connection.');
      setStatus('error');
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-md items-center justify-center px-6 py-16">
      <form onSubmit={handleSubmit} className="w-full rounded-2xl border border-slate-800 bg-slate-900/70 p-8 shadow-xl" noValidate>
        <h1 className="mb-2 text-2xl font-semibold text-slate-50">Choose a new password</h1>
        <p className="mb-6 text-sm text-slate-400">Enter a new password for your account.</p>

        {status === 'success' ? (
          <div className="rounded-lg border border-emerald-700 bg-emerald-900/30 p-4 text-sm text-emerald-300">
            Password updated! Redirecting to sign in…
          </div>
        ) : (
          <>
            <label className="mb-4 block text-sm text-slate-300">
              New password
              <input
                className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </label>
            {error ? <p className="mb-4 text-sm text-red-400">{error}</p> : null}
            <Button type="submit" className="w-full" disabled={status === 'submitting'}>
              {status === 'submitting' ? 'Updating…' : 'Update password'}
            </Button>
          </>
        )}

        <p className="mt-4 text-center text-sm text-slate-400">
          <Link to="/login" className="text-indigo-400 hover:text-indigo-300">
            Back to sign in
          </Link>
        </p>
      </form>
    </main>
  );
}
