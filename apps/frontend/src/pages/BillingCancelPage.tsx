import { Link } from 'react-router-dom';
import { Button } from '../components/Button';

export function BillingCancelPage() {
  return (
    <div className="mx-auto max-w-lg p-8 text-center">
      <h1 className="text-2xl font-semibold text-slate-50">Checkout cancelled</h1>
      <p className="mt-3 text-slate-400">
        Your subscription was not changed. You can upgrade whenever you are ready.
      </p>
      <Link to="/billing" className="mt-6 inline-block">
        <Button variant="secondary">Back to billing</Button>
      </Link>
    </div>
  );
}
