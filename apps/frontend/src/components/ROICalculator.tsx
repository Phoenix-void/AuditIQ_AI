import { useState } from 'react';
import { z } from 'zod';
import { Button } from './Button';

const schema = z.object({
  employeeCount: z.number().int().positive().max(100000),
  avgHourlyRate: z.number().positive().max(1000),
  hoursSpentWeekly: z.number().positive().max(168),
  automationPotential: z.number().min(0).max(100),
});

type Inputs = z.infer<typeof schema>;

type Result = {
  annualHoursSaved: number;
  annualSavings: number;
  efficiencyGainPct: number;
  fteEquivalent: number;
};

function calculateRoi(inputs: Inputs): Result {
  const { employeeCount, avgHourlyRate, hoursSpentWeekly, automationPotential } = inputs;
  // Assume the hours spent weekly are per relevant employee (use a fraction of headcount)
  const affectedEmployees = Math.max(1, Math.round(employeeCount * 0.4));
  const weeklyHoursSaved = affectedEmployees * hoursSpentWeekly * (automationPotential / 100);
  const annualHoursSaved = weeklyHoursSaved * 52;
  const annualSavings = annualHoursSaved * avgHourlyRate;
  const totalWeeklyHours = affectedEmployees * hoursSpentWeekly;
  const efficiencyGainPct = totalWeeklyHours > 0 ? (weeklyHoursSaved / totalWeeklyHours) * 100 : 0;
  const fteEquivalent = annualHoursSaved / 2080; // 40h * 52 weeks
  return {
    annualHoursSaved: Math.round(annualHoursSaved),
    annualSavings: Math.round(annualSavings),
    efficiencyGainPct: Math.round(efficiencyGainPct * 10) / 10,
    fteEquivalent: Math.round(fteEquivalent * 10) / 10,
  };
}

export function ROICalculator() {
  const [inputs, setInputs] = useState<Inputs>({
    employeeCount: 50,
    avgHourlyRate: 35,
    hoursSpentWeekly: 10,
    automationPotential: 40,
  });
  const [errors, setErrors] = useState<Partial<Record<keyof Inputs, string>>>({});
  const [result, setResult] = useState<Result | null>(null);

  function update<K extends keyof Inputs>(key: K, raw: string) {
    const value = raw === '' ? 0 : Number(raw);
    setInputs((prev) => ({ ...prev, [key]: value }));
    setErrors((prev) => ({ ...prev, [key]: undefined }));
  }

  function handleCalculate() {
    const parsed = schema.safeParse(inputs);
    if (!parsed.success) {
      const fieldErrors: Partial<Record<keyof Inputs, string>> = {};
      for (const issue of parsed.error.issues) {
        const key = issue.path[0] as keyof Inputs;
        if (!fieldErrors[key]) fieldErrors[key] = issue.message;
      }
      setErrors(fieldErrors);
      setResult(null);
      return;
    }
    setResult(calculateRoi(parsed.data));
  }

  return (
    <section className="mx-auto max-w-3xl px-6 py-16" aria-label="ROI Calculator">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-8 shadow-xl">
        <h2 className="mb-2 text-2xl font-semibold text-slate-50">Estimate your savings</h2>
        <p className="mb-6 text-sm text-slate-400">
          See how much time and money automation could return to your team.
        </p>

        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block text-sm text-slate-300">
            Employees
            <input
              type="number"
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={inputs.employeeCount}
              onChange={(e) => update('employeeCount', e.target.value)}
              aria-invalid={Boolean(errors.employeeCount)}
            />
            {errors.employeeCount ? <span className="mt-1 block text-xs text-red-400">{errors.employeeCount}</span> : null}
          </label>

          <label className="block text-sm text-slate-300">
            Avg hourly rate ($)
            <input
              type="number"
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={inputs.avgHourlyRate}
              onChange={(e) => update('avgHourlyRate', e.target.value)}
              aria-invalid={Boolean(errors.avgHourlyRate)}
            />
            {errors.avgHourlyRate ? <span className="mt-1 block text-xs text-red-400">{errors.avgHourlyRate}</span> : null}
          </label>

          <label className="block text-sm text-slate-300">
            Hours spent weekly (per employee)
            <input
              type="number"
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={inputs.hoursSpentWeekly}
              onChange={(e) => update('hoursSpentWeekly', e.target.value)}
              aria-invalid={Boolean(errors.hoursSpentWeekly)}
            />
            {errors.hoursSpentWeekly ? <span className="mt-1 block text-xs text-red-400">{errors.hoursSpentWeekly}</span> : null}
          </label>

          <label className="block text-sm text-slate-300">
            Automation potential (%)
            <input
              type="number"
              className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-slate-100"
              value={inputs.automationPotential}
              onChange={(e) => update('automationPotential', e.target.value)}
              aria-invalid={Boolean(errors.automationPotential)}
            />
            {errors.automationPotential ? <span className="mt-1 block text-xs text-red-400">{errors.automationPotential}</span> : null}
          </label>
        </div>

        <Button className="mt-6" onClick={handleCalculate}>
          Calculate savings
        </Button>

        {result ? (
          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            <div className="rounded-xl border border-indigo-700 bg-indigo-900/30 p-4">
              <p className="text-xs uppercase tracking-wide text-indigo-300">Estimated annual savings</p>
              <p className="text-2xl font-semibold text-slate-50">${result.annualSavings.toLocaleString()}</p>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-800/40 p-4">
              <p className="text-xs uppercase tracking-wide text-slate-400">Hours saved / year</p>
              <p className="text-2xl font-semibold text-slate-50">{result.annualHoursSaved.toLocaleString()}</p>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-800/40 p-4">
              <p className="text-xs uppercase tracking-wide text-slate-400">Efficiency gain</p>
              <p className="text-2xl font-semibold text-slate-50">{result.efficiencyGainPct}%</p>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-800/40 p-4">
              <p className="text-xs uppercase tracking-wide text-slate-400">FTE equivalent</p>
              <p className="text-2xl font-semibold text-slate-50">{result.fteEquivalent}</p>
            </div>
          </div>
        ) : null}
      </div>
    </section>
  );
}
