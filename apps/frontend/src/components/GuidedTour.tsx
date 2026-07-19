import { useState, useEffect } from 'react';
import { Button } from './Button';

type TourStep = {
  title: string;
  body: string;
  target: string;
};

const TOUR_STEPS: TourStep[] = [
  {
    title: 'Welcome to AuditIQ',
    body: 'Let’s take a quick tour of your workspace. You can skip anytime.',
    target: 'tour-welcome',
  },
  {
    title: 'Your Dashboard',
    body: 'Track completed audits, savings, and usage at a glance.',
    target: 'tour-dashboard',
  },
  {
    title: 'Start an Audit',
    body: 'Launch a new diagnostic audit whenever you’re ready.',
    target: 'tour-audit',
  },
  {
    title: 'You’re all set',
    body: 'Explore freely. Your progress is saved automatically.',
    target: 'tour-done',
  },
];

const STORAGE_KEY = 'auditiq-tour-completed';

export function GuidedTour() {
  const [open, setOpen] = useState(false);
  const [step, setStep] = useState(0);

  useEffect(() => {
    const completed = localStorage.getItem(STORAGE_KEY);
    if (!completed) {
      setOpen(true);
    }
  }, []);

  function finish() {
    localStorage.setItem(STORAGE_KEY, 'true');
    setOpen(false);
  }

  function next() {
    if (step >= TOUR_STEPS.length - 1) {
      finish();
    } else {
      setStep((s) => s + 1);
    }
  }

  if (!open) return null;

  const current = TOUR_STEPS[step];
  const isLast = step === TOUR_STEPS.length - 1;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4"
      role="dialog"
      aria-modal="true"
      aria-label="Product walkthrough"
      data-tour-step={current.target}
      onClick={finish}
    >
      <div
        className="w-full max-w-sm rounded-2xl border border-slate-700 bg-slate-900 p-6 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <h2 className="mb-2 text-lg font-semibold text-slate-50">{current.title}</h2>
        <p className="mb-6 text-sm text-slate-300">{current.body}</p>
        <div className="flex items-center justify-between">
          <span className="text-xs text-slate-400">
            Step {step + 1} of {TOUR_STEPS.length}
          </span>
          <div className="flex gap-2">
            <Button variant="secondary" onClick={finish}>
              Skip
            </Button>
            <Button onClick={next}>{isLast ? 'Finish' : 'Next'}</Button>
          </div>
        </div>
      </div>
    </div>
  );
}
