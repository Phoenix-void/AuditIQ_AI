type CardProps = {
  title: string;
  description: string;
};

export function Card({ title, description }: CardProps) {
  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 shadow-lg shadow-slate-950/20 backdrop-blur">
      <h2 className="mb-2 text-lg font-semibold text-slate-50">{title}</h2>
      <p className="text-sm text-slate-400">{description}</p>
    </section>
  );
}
