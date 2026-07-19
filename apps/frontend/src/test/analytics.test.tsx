import { describe, expect, it, vi, beforeEach, afterEach } from 'vitest';
import { trackFunnelEvent } from '../lib/analytics';

describe('trackFunnelEvent', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.resetAllMocks();
  });

  it('uses sendBeacon when available', () => {
    const beacon = vi.fn(() => true);
    vi.stubGlobal('navigator', { ...navigator, sendBeacon: beacon });

    trackFunnelEvent({ event: 'landing_viewed' });

    expect(beacon).toHaveBeenCalledTimes(1);
    const [url, blob] = beacon.mock.calls[0];
    expect(url).toContain('/analytics/funnel');
    expect(blob).toBeInstanceOf(Blob);
  });

  it('falls back to fetch with keepalive when sendBeacon is missing', () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 202 }));
    vi.stubGlobal('fetch', fetchMock);
    const navWithoutBeacon = { ...navigator };
    delete (navWithoutBeacon as Record<string, unknown>).sendBeacon;
    vi.stubGlobal('navigator', navWithoutBeacon);

    trackFunnelEvent({ event: 'registration_started', step: 'email' });

    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toContain('/analytics/funnel');
    expect(init.keepalive).toBe(true);
  });

  it('does not throw when analytics call fails', () => {
    const fetchMock = vi.fn().mockRejectedValue(new Error('network'));
    vi.stubGlobal('fetch', fetchMock);
    const navWithoutBeacon = { ...navigator };
    delete (navWithoutBeacon as Record<string, unknown>).sendBeacon;
    vi.stubGlobal('navigator', navWithoutBeacon);

    expect(() => trackFunnelEvent({ event: 'registration_completed' })).not.toThrow();
  });
});
