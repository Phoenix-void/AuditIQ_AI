import { useEffect, useState } from 'react';
import { Button } from '../components/Button';
import { fetchPlans, fetchSubscription, startCheckout, type Plan, type SubscriptionState } from '../lib/billing';

const PLAN_PRICES: Record<string, string> = {
  free: '$0',
  pro: '$49',
  enterprise: 'Custom',
};

const PLAN_DESCRIPTIONS: Record<string, string> = {
  free: 'For individuals exploring their first operations audit.',
  pro: 'For teams scaling transformation with richer reporting.',
  enterprise: 'For regulated organizations needing controls and governance.',
};

export function BillingPage() {
  const [plans, setPlans] = useState<Plan[]>([]);
  const [subscription, setSubscription] = useState<SubscriptionState | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [upgrading, setUpgrading] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    Promise.all([fetchPlans(), fetchSubscription()])
      .then(([p, sub]) => {
        if (!active) return;
        setPlans(p);
        setSubscription(sub);
      })
      .catch((e) => active && setError(e.message))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, []);

  async function handleUpgrade(plan: string) {
    setUpgrading(plan);
    setError(null);
    try {
      const { url } = await startCheckout(plan);
      window.location.href = url;
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setUpgrading(null);
    }
  }

  if (loading) {
    return <div className="p-8 text-slate-400">Loading billing…</div>;
  }

  return (
    <div className="mx-auto max-w-5xl p-8">
      <h1 className="text-2xl font-semibold text-slate-50">Billing &amp; Plans</h1>

      {subscription && (
        <div className="mt-4 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-slate-300">
          <p>
            Current plan: <span className="font-semibold text-slate-50">{subscription.plan_tier}</span>{' '}
            <span className="text-slate-500">({subscription.status})</span>
          </p>
          {subscription.current_period_end && (
            <p className="mt-1 text-sm text-slate-500">Renews: {subscription.current_period_end}</p>
          )}
        </div>
      )}

      {error && (
        <div className="mt-4 rounded-lg border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-300">{error}</div>
      )}

      <div className="mt-8 grid gap-6 md:grid-cols-3">
        {plans.map((plan) => {
          const isCurrent = subscription?.plan_tier === plan.tier;
          return (
            <section
              key={plan.tier}
              className={`rounded-2xl border p-6 ${
                isCurrent ? 'border-emerald-500 bg-emerald-500/10' : 'border-slate-800 bg-slate-900/60'
              }`}
            >
              <h3 className="text-lg font-semibold capitalize text-slate-50">{plan.tier}</h3>
              <p className="mt-2 text-sm text-slate-400">{PLAN_DESCRIPTIONS[plan.tier]}</p>
              <p className="mt-6 text-4xl font-semibold text-slate-50">{PLAN_PRICES[plan.tier]}</p>
              <p className="mt-2 text-sm text-slate-400">per month</p>
              <Button
                className="mt-6 w-full"
                variant={isCurrent ? 'secondary' : 'primary'}
                disabled={isCurrent || upgrading !== null}
                onClick={() => handleUpgrade(plan.tier)}
              >
                {isCurrent ? 'Current plan' : upgrading === plan.tier ? 'Redirecting…' : 'Upgrade'}
              </Button>
            </section>
          );
        })}
      </div>
    </div>
  );
}
