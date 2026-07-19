type Testimonial = {
  quote: string;
  name: string;
  title: string;
  company: string;
};

const TESTIMONIALS: Testimonial[] = [
  {
    quote:
      'AuditIQ helped us pinpoint automation opportunities we had overlooked for years. The roadmap was clear and the savings were real.',
    name: 'Maria Gonzalez',
    title: 'COO',
    company: 'Brightline Retail',
  },
  {
    quote:
      'We went from scattered spreadsheets to a structured transformation plan in days. The AI readiness score was spot on.',
    name: 'James Patel',
    title: 'Head of Operations',
    company: 'Northwind Logistics',
  },
  {
    quote:
      'The phased roadmap made it easy to get buy-in from leadership. We recovered the cost within two quarters.',
    name: 'Sofia Lindqvist',
    title: 'VP of Strategy',
    company: 'Helix Health',
  },
];

export function Testimonials() {
  return (
    <section className="mx-auto max-w-6xl px-6 py-16" aria-label="Customer testimonials">
      <div className="mb-8 text-center">
        <h2 className="text-2xl font-semibold text-slate-50">Trusted by growing teams</h2>
        <p className="mt-2 text-sm text-slate-400">Real outcomes from real transformations.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-3">
        {TESTIMONIALS.map((t) => (
          <figure
            key={t.name}
            className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-xl"
          >
            <blockquote className="flex-1 text-sm text-slate-300">“{t.quote}”</blockquote>
            <figcaption className="mt-4 border-t border-slate-800 pt-4">
              <p className="font-medium text-slate-100">{t.name}</p>
              <p className="text-xs text-slate-400">
                {t.title}, {t.company}
              </p>
            </figcaption>
          </figure>
        ))}
      </div>
    </section>
  );
}
