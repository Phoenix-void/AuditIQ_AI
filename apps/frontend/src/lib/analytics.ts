const API_BASE = '/api/v1';

export type FunnelEventName =
  | 'landing_viewed'
  | 'registration_started'
  | 'registration_completed'
  | 'onboarding_started'
  | 'onboarding_completed'
  | 'first_audit_started'
  | 'first_audit_completed';

type TrackPayload = {
  event: FunnelEventName;
  step?: string;
  metadata?: Record<string, unknown>;
};

/**
 * Fire-and-forget funnel event tracking. Failures are swallowed so analytics
 * never blocks the user experience.
 */
export function trackFunnelEvent(payload: TrackPayload): void {
  try {
    const body = JSON.stringify({
      event: payload.event,
      step: payload.step,
      metadata: payload.metadata ?? {},
    });
    if (typeof navigator !== 'undefined' && 'sendBeacon' in navigator) {
      navigator.sendBeacon(`${API_BASE}/analytics/funnel`, new Blob([body], { type: 'application/json' }));
    } else {
      void fetch(`${API_BASE}/analytics/funnel`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body,
        keepalive: true,
      });
    }
  } catch {
    // Analytics must never break the UI
  }
}
