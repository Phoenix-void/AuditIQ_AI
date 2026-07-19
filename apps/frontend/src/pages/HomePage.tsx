import { useEffect } from 'react';
import { Hero } from '../components/Hero';
import { Card } from '../components/Card';
import { PricingCard } from '../components/PricingCard';
import { FAQAccordion } from '../components/FAQAccordion';
import { Footer } from '../components/Footer';
import { ROICalculator } from '../components/ROICalculator';
import { Testimonials } from '../components/Testimonials';
import { trackFunnelEvent } from '../lib/analytics';

const highlights = [
  {
    title: 'Operational diagnostics',
    description: 'Discover the processes and bottlenecks that shape your current operating model.',
  },
  {
    title: 'AI readiness scoring',
    description: 'Understand which workflows can be automated and where human oversight still matters.',
  },
  {
    title: 'Execution roadmap',
    description: 'Generate phased implementation plans, savings forecasts, and clear next steps.',
  },
];

export function HomePage() {
  useEffect(() => {
    trackFunnelEvent({ event: 'landing_viewed' });
  }, []);

  return (
    <main className="min-h-screen bg-slate-950">
      <Hero />
      <section className="mx-auto grid max-w-6xl gap-4 px-6 pb-20 md:grid-cols-3 lg:px-8">
        {highlights.map((item) => (
          <Card key={item.title} title={item.title} description={item.description} />
        ))}
      </section>
      <section className="mx-auto max-w-6xl px-6 pb-20">
        <div className="mb-6 text-center">
          <h2 className="text-2xl font-semibold text-slate-50">Simple pricing for growing teams</h2>
        </div>
        <div className="grid gap-4 md:grid-cols-3">
          <PricingCard name="Starter" price="$49" description="For early-stage teams shaping their first operations audit." />
          <PricingCard name="Growth" price="$149" description="For multi-team transformation planning with richer reporting." featured />
          <PricingCard name="Enterprise" price="Custom" description="For regulated organizations needing controls and governance." />
        </div>
      </section>
      <FAQAccordion />
      <Testimonials />
      <ROICalculator />
      <Footer />
    </main>
  );
}
