import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/Button';
import { useAuthStore } from '../store/authStore';

export function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();
  const setToken = useAuthStore((state) => state.setToken);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setError(null);

    const response = await fetch('/api/v1/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });

    if (!response.ok) {
      setError('Invalid email or password.');
      return;
    }

    const data = await response.json();
    setToken(data.access_token);
    navigate('/dashboard');
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-md items-center justify-center px-6 py-16">
      <form onSubmit={handleSubmit} className="w-full rounded-2xl border border-slate-800 bg-slate-900/70 p-8 shadow-xl">
        <h1 className="mb-2 text-2xl font-semibold text-slate-50">Sign in</h1>
        <p className="mb-6 text-sm text-slate-400">Access your AuditIQ workspace.</p>
        <label className="mb-4 block text-sm text-slate-300">
          Email
          <input className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100" type="email" value={email} onChange={(event) => setEmail(event.target.value)} required />
        </label>
        <label className="mb-6 block text-sm text-slate-300">
          Password
          <input className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100" type="password" value={password} onChange={(event) => setPassword(event.target.value)} required />
        </label>
        {error ? <p className="mb-4 text-sm text-red-400">{error}</p> : null}
        <Button type="submit" className="w-full">Continue</Button>

        <div className="mt-4 flex items-center justify-between text-sm">
          <Link to="/forgot-password" className="text-indigo-400 hover:text-indigo-300">
            Forgot password?
          </Link>
          <span className="text-slate-400">
            New?{' '}
            <Link to="/register" className="text-indigo-400 hover:text-indigo-300">
              Create account
            </Link>
          </span>
        </div>
      </form>
    </main>
  );
}
