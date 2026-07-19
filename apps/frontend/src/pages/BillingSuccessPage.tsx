import { Link } from 'react-router-dom';
import { Button } from '../components/Button';

export function BillingSuccessPage() {
  return (
    <div className="mx-auto max-w-lg p-8 text-center">
      <h1 className="text-2xl font-semibold text-slate-50">Subscription activated</h1>
      <p className="mt-3 text-slate-400">
        Thank you! Your plan upgrade was successful and your new entitlements are now active.
      </p>
      <Link to="/dashboard" className="mt-6 inline-block">
        <Button variant="primary">Go to dashboard</Button>
      </Link>
    </div>
  );
}
