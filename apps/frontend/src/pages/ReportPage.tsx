import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { Button } from '../components/Button';
import { useAuthStore } from '../store/authStore';

const API_BASE = '/api/v1';

type ReportData = {
  id: string;
  audit_id: string;
  version: number;
  ai_readiness_score: number | null;
  executive_summary: { summary?: string } | null;
  recommendations: { opportunities?: string[] } | null;
  roi: { low?: number; high?: number } | null;
  roadmap: {
    '30_days'?: string[];
    '90_days'?: string[];
    '180_days'?: string[];
    '360_days'?: string[];
  } | null;
  hitl_approved: boolean;
  created_at: string;
  updated_at: string;
};

type Tab = 'summary' | 'roi' | 'roadmap' | 'matrix';

const TABS: { key: Tab; label: string }[] = [
  { key: 'summary', label: 'Executive Summary' },
  { key: 'roi', label: 'Savings & ROI' },
  { key: 'roadmap', label: 'Implementation Roadmap' },
  { key: 'matrix', label: 'Priority Matrix' },
];

export function ReportPage() {
  const { reportId } = useParams<{ reportId: string }>();
  const token = useAuthStore((s) => s.token);
  const [report, setReport] = useState<ReportData | null>(null);
  const [tab, setTab] = useState<Tab>('summary');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [regenerating, setRegenerating] = useState(false);
  const [approving, setApproving] = useState(false);

  useEffect(() => {
    if (!reportId) return;
    setLoading(true);
    fetch(`${API_BASE}/reports/${reportId}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    })
      .then((r) => (r.ok ? r.json() : Promise.reject()))
      .then((data: ReportData) => {
        setReport(data);
        setLoading(false);
      })
      .catch(() => {
        setError('Failed to load report.');
        setLoading(false);
      });
  }, [reportId, token]);

  async function handleApprove() {
    if (!reportId) return;
    setApproving(true);
    try {
      const res = await fetch(`${API_BASE}/reports/${reportId}/approve`, {
        method: 'POST',
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (res.ok) setReport((prev) => (prev ? { ...prev, hitl_approved: true } : prev));
    } finally {
      setApproving(false);
    }
  }

  async function handleRegenerate() {
    if (!reportId) return;
    setRegenerating(true);
    try {
      const res = await fetch(`${API_BASE}/reports/${reportId}/regenerate`, {
        method: 'POST',
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (res.ok) {
        const data: ReportData = await res.json();
        setReport(data);
      }
    } finally {
      setRegenerating(false);
    }
  }

  if (loading) {
    return (
      <main className="mx-auto max-w-4xl px-6 py-16">
        <div className="h-8 w-64 animate-pulse rounded bg-slate-800" />
        <div className="mt-6 h-64 animate-pulse rounded-xl bg-slate-800" />
      </main>
    );
  }

  if (error || !report) {
    return (
      <main className="mx-auto max-w-4xl px-6 py-16 text-center">
        <p className="text-sm text-red-400">{error ?? 'Report not found.'}</p>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-4xl px-6 py-16">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold text-slate-50">Strategy Report</h1>
          <p className="mt-1 text-xs text-slate-500">Version {report.version}</p>
        </div>
        <div className="flex items-center gap-3">
          {report.hitl_approved ? (
            <span className="rounded-full bg-emerald-500/20 px-3 py-1 text-xs text-emerald-300">
              ✓ Consultant approved
            </span>
          ) : (
            <span className="rounded-full bg-amber-500/20 px-3 py-1 text-xs text-amber-300">
              Pending approval
            </span>
          )}
          <Button variant="secondary" onClick={handleApprove} disabled={approving || report.hitl_approved}>
            {report.hitl_approved ? 'Approved' : 'Approve'}
          </Button>
          <Button variant="secondary" onClick={handleRegenerate} disabled={regenerating}>
            {regenerating ? 'Regenerating…' : 'Regenerate'}
          </Button>
          <Button
            variant="secondary"
            onClick={() => {
              if (!reportId) return;
              // Trigger a real file download (reliable across browsers and test runners)
              // rather than opening a new tab, which does not produce a download event.
              const a = document.createElement('a');
              a.href = `${API_BASE}/reports/${reportId}/download`;
              a.download = `auditiq-report-${reportId}.pdf`;
              document.body.appendChild(a);
              a.click();
              a.remove();
            }}
          >
            Download PDF
          </Button>
        </div>
      </div>

      {/* Tabs */}
      <div className="mb-6 flex flex-wrap gap-2 border-b border-slate-800">
        {TABS.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-4 py-2 text-sm ${
              tab === t.key ? 'border-b-2 border-indigo-500 text-slate-50' : 'text-slate-400'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Section content */}
      <section className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
        {tab === 'summary' && (
          <div>
            <h2 className="mb-3 text-lg font-semibold text-slate-100">Executive Summary</h2>
            <p className="text-sm text-slate-300">{report.executive_summary?.summary ?? 'No summary available.'}</p>
            {report.ai_readiness_score !== null && (
              <div className="mt-4">
                <p className="text-sm text-slate-400">AI Readiness Score</p>
                <div className="mt-1 h-2 w-full overflow-hidden rounded-full bg-slate-800">
                  <div className="h-full rounded-full bg-indigo-500" style={{ width: `${report.ai_readiness_score}%` }} />
                </div>
                <p className="mt-1 text-xs text-slate-500">{report.ai_readiness_score}/100</p>
              </div>
            )}
          </div>
        )}

        {tab === 'roi' && (
          <div>
            <h2 className="mb-3 text-lg font-semibold text-slate-100">Estimated Savings &amp; ROI</h2>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-lg bg-slate-950 p-4">
                <p className="text-sm text-slate-400">Low estimate</p>
                <p className="text-2xl font-semibold text-slate-50">
                  ${((report.roi?.low ?? 0)).toLocaleString()}
                </p>
              </div>
              <div className="rounded-lg bg-slate-950 p-4">
                <p className="text-sm text-slate-400">High estimate</p>
                <p className="text-2xl font-semibold text-slate-50">
                  ${((report.roi?.high ?? 0)).toLocaleString()}
                </p>
              </div>
            </div>
            {report.recommendations?.opportunities && (
              <div className="mt-4">
                <p className="mb-2 text-sm text-slate-400">Key opportunities</p>
                <ul className="list-inside list-disc space-y-1 text-sm text-slate-300">
                  {report.recommendations.opportunities.map((o) => (
                    <li key={o}>{o}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {tab === 'roadmap' && (
          <div>
            <h2 className="mb-3 text-lg font-semibold text-slate-100">Implementation Roadmap</h2>
            {(['30_days', '90_days', '180_days', '360_days'] as const).map((phase) => (
              <div key={phase} className="mb-4">
                <p className="mb-1 text-sm font-medium text-indigo-300">
                  {phase.replace('_', '-')} plan
                </p>
                <ul className="list-inside list-disc space-y-1 text-sm text-slate-300">
                  {(report.roadmap?.[phase] ?? []).map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        )}

        {tab === 'matrix' && (
          <div>
            <h2 className="mb-3 text-lg font-semibold text-slate-100">Priority Matrix</h2>
            <p className="text-sm text-slate-400">
              The priority matrix plots opportunities by impact and effort. (Detailed matrix
              visualization available in the full report export.)
            </p>
          </div>
        )}
      </section>
    </main>
  );
}
