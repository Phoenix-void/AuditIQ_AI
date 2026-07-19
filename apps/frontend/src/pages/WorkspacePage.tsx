import { useEffect, useState } from 'react';
import { Button } from '../components/Button';
import {
  createWorkspace,
  fetchMembers,
  fetchWorkspaces,
  inviteMember,
  type Workspace,
  type WorkspaceMember,
} from '../lib/workspace';

export function WorkspacePage() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [selected, setSelected] = useState<Workspace | null>(null);
  const [members, setMembers] = useState<WorkspaceMember[]>([]);
  const [name, setName] = useState('');
  const [inviteEmail, setInviteEmail] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const ws = await fetchWorkspaces();
      setWorkspaces(ws);
      if (ws.length > 0 && !selected) {
        setSelected(ws[0]);
        setMembers(await fetchMembers(ws[0].id));
      }
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function handleCreate() {
    if (!name.trim()) return;
    try {
      const ws = await createWorkspace(name.trim());
      setName('');
      await load();
      setSelected(ws);
      setMembers([]);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleInvite() {
    if (!selected || !inviteEmail.trim()) return;
    try {
      await inviteMember(selected.id, inviteEmail.trim());
      setInviteEmail('');
      setMembers(await fetchMembers(selected.id));
    } catch (e) {
      setError((e as Error).message);
    }
  }

  if (loading) {
    return <div className="p-8 text-slate-400">Loading workspaces…</div>;
  }

  return (
    <div className="mx-auto max-w-4xl p-8">
      <h1 className="text-2xl font-semibold text-slate-50">Workspaces</h1>

      {error && (
        <div className="mt-4 rounded-lg border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-300">{error}</div>
      )}

      <div className="mt-6 flex gap-2">
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="New workspace name"
          className="flex-1 rounded-lg border border-slate-800 bg-slate-900/60 px-3 py-2 text-slate-100 outline-none focus:border-indigo-500"
        />
        <Button variant="primary" onClick={handleCreate}>
          Create
        </Button>
      </div>

      <div className="mt-8 grid gap-6 md:grid-cols-2">
        <section>
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">Your workspaces</h2>
          <ul className="space-y-2">
            {workspaces.map((ws) => (
              <li key={ws.id}>
                <button
                  onClick={async () => {
                    setSelected(ws);
                    setMembers(await fetchMembers(ws.id));
                  }}
                  className={`w-full rounded-lg border px-4 py-3 text-left ${
                    selected?.id === ws.id ? 'border-indigo-500 bg-indigo-500/10' : 'border-slate-800 bg-slate-900/60'
                  }`}
                >
                  <span className="font-medium text-slate-100">{ws.name}</span>
                </button>
              </li>
            ))}
            {workspaces.length === 0 && <li className="text-sm text-slate-500">No workspaces yet.</li>}
          </ul>
        </section>

        <section>
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">Members</h2>
          {selected ? (
            <>
              <ul className="space-y-2">
                {members.map((m) => (
                  <li key={m.id} className="rounded-lg border border-slate-800 bg-slate-900/60 px-4 py-2 text-slate-300">
                    <span className="text-slate-100">{m.user_id.slice(0, 8)}</span>{' '}
                    <span className="text-xs text-slate-500">({m.role})</span>
                  </li>
                ))}
                {members.length === 0 && <li className="text-sm text-slate-500">No members yet.</li>}
              </ul>
              <div className="mt-4 flex gap-2">
                <input
                  value={inviteEmail}
                  onChange={(e) => setInviteEmail(e.target.value)}
                  placeholder="member@example.com"
                  className="flex-1 rounded-lg border border-slate-800 bg-slate-900/60 px-3 py-2 text-slate-100 outline-none focus:border-indigo-500"
                />
                <Button variant="secondary" onClick={handleInvite}>
                  Invite
                </Button>
              </div>
            </>
          ) : (
            <p className="text-sm text-slate-500">Select a workspace to manage members.</p>
          )}
        </section>
      </div>
    </div>
  );
}
