import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { StatsCard } from '../components/StatsCard';
import { Button } from '../components/Button';
import { useAuthStore } from '../store/authStore';

const API_BASE = '/api/v1';

type DashboardSummary = {
  completed_audits: number;
  draft_audits: number;
  total_audits: number;
  estimated_savings: number;
  plan_status: string;
  audit_quota: number;
  audits_used: number;
};

type AuditItem = {
  id: string;
  business_id: string;
  status: string;
  created_at: string;
  updated_at: string;
  report_id: string | null;
};

type AuditList = {
  items: AuditItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
};

type SummaryState = 'loading' | 'ready' | 'error';
type AuditState = 'loading' | 'ready' | 'error' | 'empty';

const STATUS_LABELS: Record<string, string> = {
  draft: 'Draft',
  processing: 'Processing',
  completed: 'Completed',
  failed: 'Failed',
};

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [summaryState, setSummaryState] = useState<SummaryState>('loading');

  const [audits, setAudits] = useState<AuditList | null>(null);
  const [auditState, setAuditState] = useState<AuditState>('loading');

  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [search, setSearch] = useState<string>('');

  const token = typeof localStorage !== 'undefined' ? localStorage.getItem('auditiq-auth') : null;
  const authToken = token ? JSON.parse(token)?.state?.token : null;
  const navigate = useNavigate();
  const clearToken = useAuthStore((state) => state.clearToken);

  // If the session is no longer valid (e.g. expired token), clear it and send
  // the user back to login instead of repeatedly firing 401 requests.
  const handleUnauthorized = useCallback(() => {
    clearToken();
    navigate('/login', { replace: true });
  }, [clearToken, navigate]);

  const loadSummary = useCallback(() => {
    setSummaryState('loading');
    fetch(`${API_BASE}/dashboard/summary`, {
      headers: authToken ? { Authorization: `Bearer ${authToken}` } : {},
    })
      .then((r) => {
        if (r.status === 401) {
          handleUnauthorized();
          return Promise.reject();
        }
        return r.ok ? r.json() : Promise.reject();
      })
      .then((data: DashboardSummary) => {
        setSummary(data);
        setSummaryState('ready');
      })
      .catch(() => setSummaryState('error'));
  }, [authToken, handleUnauthorized]);

  const loadAudits = useCallback(() => {
    setAuditState('loading');
    const params = new URLSearchParams({
      page: String(page),
      page_size: '10',
      sort: 'updated_at',
    });
    if (statusFilter) params.set('status', statusFilter);
    if (search) params.set('search', search);

    fetch(`${API_BASE}/dashboard/audits?${params.toString()}`, {
      headers: authToken ? { Authorization: `Bearer ${authToken}` } : {},
    })
      .then((r) => {
        if (r.status === 401) {
          handleUnauthorized();
          return Promise.reject();
        }
        return r.ok ? r.json() : Promise.reject();
      })
      .then((data: AuditList) => {
        setAudits(data);
        setAuditState(data.items.length === 0 ? 'empty' : 'ready');
      })
      .catch(() => setAuditState('error'));
  }, [authToken, page, statusFilter, search, handleUnauthorized]);

  useEffect(() => {
    loadSummary();
  }, [loadSummary]);

  useEffect(() => {
    loadAudits();
  }, [loadAudits]);

  const usedPct = summary && summary.audit_quota > 0
    ? Math.min(100, Math.round((summary.audits_used / summary.audit_quota) * 100))
    : 0;

  return (
    <main className="mx-auto max-w-6xl px-6 py-16" data-tour-step="tour-dashboard">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.3em] text-indigo-400">Workspace</p>
          <h1 className="text-3xl font-semibold text-slate-50">Your AuditIQ dashboard</h1>
        </div>
        <Link to="/audit" data-tour-step="tour-audit">
          <Button>Start audit</Button>
        </Link>
      </div>

      {/* Credit / plan status header */}
      <div className="mb-6 rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
        {summaryState === 'loading' ? (
          <div className="h-4 w-48 animate-pulse rounded bg-slate-700" />
        ) : summaryState === 'error' ? (
          <p className="text-sm text-red-400">Could not load plan status. Please retry.</p>
        ) : summary ? (
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-sm text-slate-400">
                Plan: <span className="font-semibold text-slate-100">{summary.plan_status.toUpperCase()}</span>
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {summary.audits_used} of {summary.audit_quota} audits used
              </p>
            </div>
            <div className="h-2 w-40 overflow-hidden rounded-full bg-slate-800">
              <div className="h-full rounded-full bg-indigo-500" style={{ width: `${usedPct}%` }} />
            </div>
            <Link
              to="/billing"
              className="rounded-lg border border-indigo-500/50 px-3 py-1.5 text-sm text-indigo-300 hover:bg-indigo-500/10"
            >
              Manage plan
            </Link>
          </div>
        ) : null}
      </div>

      {/* KPI grid */}
      <div className="grid gap-4 md:grid-cols-3">
        {summaryState === 'loading' ? (
          <>
            <div className="h-28 animate-pulse rounded-2xl bg-slate-800" />
            <div className="h-28 animate-pulse rounded-2xl bg-slate-800" />
            <div className="h-28 animate-pulse rounded-2xl bg-slate-800" />
          </>
        ) : summaryState === 'error' ? (
          <p className="text-sm text-red-400">Failed to load metrics.</p>
        ) : summary ? (
          <>
            <StatsCard title="Completed audits" value={summary.completed_audits.toString()} detail="Across your active initiatives" />
            <StatsCard title="Estimated savings" value={`$${summary.estimated_savings.toLocaleString()}`} detail="Based on current automation opportunities" />
            <StatsCard title="Draft audits" value={summary.draft_audits.toString()} detail="In-progress diagnostics" />
          </>
        ) : null}
      </div>

      {/* Audits management table */}
      <section className="mt-10">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-xl font-semibold text-slate-50">Your audits</h2>
          <div className="flex flex-wrap items-center gap-2">
            <input
              type="search"
              placeholder="Search audits…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
              aria-label="Search audits"
            />
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
              aria-label="Filter by status"
            >
              <option value="">All statuses</option>
              {Object.entries(STATUS_LABELS).map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))}
            </select>
          </div>
        </div>

        {auditState === 'loading' ? (
          <div className="space-y-2">
            {Array.from({ length: 4 }).map((_, i) => (
              <div key={i} className="h-12 animate-pulse rounded-lg bg-slate-800" />
            ))}
          </div>
        ) : auditState === 'error' ? (
          <div className="rounded-xl border border-red-900/50 bg-red-950/30 p-6 text-center">
            <p className="text-sm text-red-300">Could not load audits.</p>
            <Button variant="secondary" className="mt-3" onClick={() => loadAudits()}>Retry</Button>
          </div>
        ) : auditState === 'empty' ? (
          <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-10 text-center">
            <p className="text-lg font-medium text-slate-100">No audits yet</p>
            <p className="mt-2 text-sm text-slate-400">
              Start your first diagnostic to uncover automation opportunities.
            </p>
            <Link to="/audit" className="mt-4 inline-block">
              <Button>Start your first audit</Button>
            </Link>
          </div>
        ) : audits ? (
          <>
            <div className="overflow-x-auto rounded-xl border border-slate-800">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-900/80 text-slate-400">
                  <tr>
                    <th className="px-4 py-3 font-medium">Audit ID</th>
                    <th className="px-4 py-3 font-medium">Status</th>
                    <th className="px-4 py-3 font-medium">Updated</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {audits.items.map((audit) => (
                    <tr key={audit.id} className="text-slate-200">
                      <td className="px-4 py-3 font-mono text-xs">{audit.id.slice(0, 8)}</td>
                      <td className="px-4 py-3">
                        <span className="rounded-full bg-slate-800 px-2 py-1 text-xs text-slate-300">
                          {STATUS_LABELS[audit.status] ?? audit.status}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-slate-400">
                        {new Date(audit.updated_at).toLocaleDateString()}
                      </td>
                      <td className="px-4 py-3">
                        {audit.report_id ? (
                          <Link
                            to={`/reports/${audit.report_id}`}
                            className="rounded-lg border border-indigo-500/50 px-3 py-1 text-xs text-indigo-300 hover:bg-indigo-500/10"
                          >
                            View report
                          </Link>
                        ) : (
                          <span className="text-xs text-slate-600">—</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {audits.total_pages > 1 && (
              <div className="mt-4 flex items-center justify-between text-sm text-slate-400">
                <span>
                  Page {audits.page} of {audits.total_pages}
                </span>
                <div className="flex gap-2">
                  <Button
                    variant="secondary"
                    disabled={audits.page <= 1}
                    onClick={() => setPage((p) => Math.max(1, p - 1))}
                  >
                    Previous
                  </Button>
                  <Button
                    variant="secondary"
                    disabled={audits.page >= audits.total_pages}
                    onClick={() => setPage((p) => Math.min(audits.total_pages, p + 1))}
                  >
                    Next
                  </Button>
                </div>
              </div>
            )}
          </>
        ) : null}
      </section>
    </main>
  );
}
