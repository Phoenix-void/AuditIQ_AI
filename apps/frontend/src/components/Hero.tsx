import { Button } from './Button';

export function Hero() {
  return (
    <section className="mx-auto flex max-w-6xl flex-col items-center gap-8 px-6 py-20 text-center lg:px-8">
      <div className="inline-flex rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3 py-1 text-sm text-indigo-300">
        Enterprise-grade AI business transformation advisor
      </div>
      <div className="max-w-3xl space-y-4">
        <h1 className="text-4xl font-semibold tracking-tight text-slate-50 sm:text-5xl">
          Turn operational complexity into a clear transformation roadmap.
        </h1>
        <p className="text-lg text-slate-400 sm:text-xl">
          AuditIQ gives teams a premium workspace for diagnostics, ROI estimates, AI readiness reviews, and implementation planning.
        </p>
      </div>
      <div className="flex flex-wrap items-center justify-center gap-3">
        <Button>Start your audit</Button>
        <Button variant="secondary">Explore platform</Button>
      </div>
    </section>
  );
}
