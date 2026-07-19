const API_BASE = '/api/v1';

function authHeaders(): Record<string, string> {
  const raw = localStorage.getItem('auditiq-auth');
  const token = raw ? JSON.parse(raw).state?.token : null;
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export type Plan = {
  tier: string;
  price_id: string;
};

export type SubscriptionState = {
  plan_tier: string;
  status: string;
  current_period_end: string | null;
  entitlements: Record<string, unknown>;
};

export async function fetchPlans(): Promise<Plan[]> {
  const res = await fetch(`${API_BASE}/billing/plans`);
  if (!res.ok) throw new Error('Failed to load plans');
  const data = await res.json();
  return data.plans as Plan[];
}

export async function fetchSubscription(): Promise<SubscriptionState> {
  const res = await fetch(`${API_BASE}/billing/subscription`, { headers: authHeaders() });
  if (!res.ok) throw new Error('Failed to load subscription');
  return (await res.json()) as SubscriptionState;
}

export async function startCheckout(plan: string): Promise<{ url: string }> {
  const res = await fetch(`${API_BASE}/billing/checkout`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({
      plan,
      success_url: `${window.location.origin}/billing/success`,
      cancel_url: `${window.location.origin}/billing/cancel`,
    }),
  });
  if (!res.ok) throw new Error('Failed to start checkout');
  return (await res.json()) as { url: string };
}
