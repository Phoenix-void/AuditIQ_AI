import { useState } from 'react';
import { Link } from 'react-router-dom';
import { z } from 'zod';
import { Button } from '../components/Button';

const API_BASE = '/api/v1';

const schema = z.object({
  email: z.string().email('Enter a valid email address.'),
});

type Status = 'idle' | 'submitting' | 'sent' | 'error';

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<Status>('idle');

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setError(null);

    const parsed = schema.safeParse({ email });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? 'Invalid email.');
      return;
    }

    setStatus('submitting');
    try {
      const response = await fetch(`${API_BASE}/auth/forgot-password`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email }),
      });
      if (!response.ok) {
        setError('Unable to process request. Please try again.');
        setStatus('error');
        return;
      }
      setStatus('sent');
    } catch {
      setError('Network error. Please check your connection.');
      setStatus('error');
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-md items-center justify-center px-6 py-16">
      <form onSubmit={handleSubmit} className="w-full rounded-2xl border border-slate-800 bg-slate-900/70 p-8 shadow-xl" noValidate>
        <h1 className="mb-2 text-2xl font-semibold text-slate-50">Reset your password</h1>
        <p className="mb-6 text-sm text-slate-400">
          Enter your email and we'll send you a reset link.
        </p>

        {status === 'sent' ? (
          <div className="rounded-lg border border-emerald-700 bg-emerald-900/30 p-4 text-sm text-emerald-300">
            If an account exists for <strong>{email}</strong>, a reset link has been sent.
          </div>
        ) : (
          <>
            <label className="mb-4 block text-sm text-slate-300">
              Email
              <input
                className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </label>
            {error ? <p className="mb-4 text-sm text-red-400">{error}</p> : null}
            <Button type="submit" className="w-full" disabled={status === 'submitting'}>
              {status === 'submitting' ? 'Sending…' : 'Send reset link'}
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
