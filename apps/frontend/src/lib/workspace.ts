const API_BASE = '/api/v1';

function authHeaders(): Record<string, string> {
  const raw = localStorage.getItem('auditiq-auth');
  const token = raw ? JSON.parse(raw).state?.token : null;
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export type Workspace = {
  id: string;
  name: string;
  owner_id: string;
};

export type WorkspaceMember = {
  id: string;
  workspace_id: string;
  user_id: string;
  role: string;
};

export async function fetchWorkspaces(): Promise<Workspace[]> {
  const res = await fetch(`${API_BASE}/workspaces`, { headers: authHeaders() });
  if (!res.ok) throw new Error('Failed to load workspaces');
  return (await res.json()) as Workspace[];
}

export async function createWorkspace(name: string): Promise<Workspace> {
  const res = await fetch(`${API_BASE}/workspaces`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ name }),
  });
  if (!res.ok) throw new Error('Failed to create workspace');
  return (await res.json()) as Workspace;
}

export async function inviteMember(workspaceId: string, email: string, role = 'member'): Promise<WorkspaceMember> {
  const res = await fetch(`${API_BASE}/workspaces/${workspaceId}/invite`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ email, role }),
  });
  if (!res.ok) throw new Error('Failed to invite member');
  return (await res.json()) as WorkspaceMember;
}

export async function fetchMembers(workspaceId: string): Promise<WorkspaceMember[]> {
  const res = await fetch(`${API_BASE}/workspaces/${workspaceId}/members`, { headers: authHeaders() });
  if (!res.ok) throw new Error('Failed to load members');
  return (await res.json()) as WorkspaceMember[];
}
