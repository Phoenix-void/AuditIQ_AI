type PricingCardProps = {
  name: string;
  price: string;
  description: string;
  featured?: boolean;
};

export function PricingCard({ name, price, description, featured = false }: PricingCardProps) {
  return (
    <section className={`rounded-2xl border p-6 ${featured ? 'border-indigo-500 bg-indigo-500/10' : 'border-slate-800 bg-slate-900/60'}`}>
      <h3 className="text-lg font-semibold text-slate-50">{name}</h3>
      <p className="mt-2 text-sm text-slate-400">{description}</p>
      <p className="mt-6 text-4xl font-semibold text-slate-50">{price}</p>
      <p className="mt-2 text-sm text-slate-400">per month</p>
    </section>
  );
}
