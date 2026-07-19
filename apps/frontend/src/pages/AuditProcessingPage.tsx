import { useEffect, useRef, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/Button';
import { useAuthStore } from '../store/authStore';

const API_BASE = '/api/v1';

type ProgressState = 'idle' | 'processing' | 'completed' | 'failed' | 'error';

const STAGES = [
  'Validating intake',
  'Extracting document context',
  'Running AI analysis',
  'Compiling roadmap',
  'Finalizing report',
];

export function AuditProcessingPage() {
  const { auditId } = useParams<{ auditId: string }>();
  const navigate = useNavigate();
  const token = useAuthStore((s) => s.token);
  const [state, setState] = useState<ProgressState>('idle');
  const [stageIndex, setStageIndex] = useState(0);
  const [message, setMessage] = useState<string>('');
  const eventSourceRef = useRef<EventSource | null>(null);
  const finishedRef = useRef(false);

  useEffect(() => {
    if (!auditId) return;

    setState('processing');
    finishedRef.current = false;

    // Simulate stage progression while the SSE stream reports real status.
    const stageTimer = setInterval(() => {
      setStageIndex((i) => Math.min(STAGES.length - 1, i + 1));
    }, 1500);

    const url = `${API_BASE}/audits/${auditId}/stream${token ? `?token=${encodeURIComponent(token)}` : ''}`;
    const es = new EventSource(url);
    eventSourceRef.current = es;

    es.onmessage = (ev) => {
      try {
        const data = JSON.parse(ev.data);
        if (data.event === 'done' || data.status === 'completed') {
          finishedRef.current = true;
          setState('completed');
          clearInterval(stageTimer);
          es.close();
        } else if (data.event === 'error' || data.status === 'failed') {
          finishedRef.current = true;
          setState('failed');
          setMessage('Audit processing failed. Please try again.');
          clearInterval(stageTimer);
          es.close();
        }
      } catch {
        // ignore malformed events
      }
    };

    es.onerror = () => {
      // SSE closes after the one-shot event is delivered; only treat as an
      // error if we never received a terminal (done/failed) event.
      if (!finishedRef.current) {
        setState('error');
        setMessage('Connection to processing stream lost.');
      }
      es.close();
    };

    return () => {
      clearInterval(stageTimer);
      es.close();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [auditId]);

  return (
    <main className="mx-auto max-w-2xl px-6 py-20 text-center">
      <h1 className="text-2xl font-semibold text-slate-50">Generating your audit</h1>
      <p className="mt-2 text-sm text-slate-400">
        Our AI is analyzing your business context and building a transformation roadmap.
      </p>

      <div className="mt-10 space-y-3 text-left">
        {STAGES.map((stage, i) => {
          const done = state === 'completed' || i < stageIndex;
          const active = state === 'processing' && i === stageIndex;
          return (
            <div
              key={stage}
              className={`flex items-center gap-3 rounded-lg border px-4 py-3 ${
                done ? 'border-emerald-500/40 bg-emerald-500/10' : active ? 'border-indigo-500/40 bg-indigo-500/10' : 'border-slate-800 bg-slate-900/50'
              }`}
            >
              <span
                className={`flex h-6 w-6 items-center justify-center rounded-full text-xs ${
                  done ? 'bg-emerald-500 text-white' : active ? 'bg-indigo-500 text-white animate-pulse' : 'bg-slate-700 text-slate-400'
                }`}
              >
                {done ? '✓' : i + 1}
              </span>
              <span className={`text-sm ${done || active ? 'text-slate-100' : 'text-slate-500'}`}>{stage}</span>
            </div>
          );
        })}
      </div>

      {state === 'completed' ? (
        <div className="mt-8">
          <p className="mb-4 text-sm text-emerald-400">Your audit is ready.</p>
          <Link to="/dashboard">
            <Button>View dashboard</Button>
          </Link>
        </div>
      ) : null}

      {state === 'failed' || state === 'error' ? (
        <div className="mt-8">
          <p className="mb-4 text-sm text-red-400">{message}</p>
          <Button variant="secondary" onClick={() => navigate('/audit')}>
            Start over
          </Button>
        </div>
      ) : null}
    </main>
  );
}
