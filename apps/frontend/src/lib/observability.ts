/**
 * Frontend observability: PostHog (product analytics) and Sentry (error monitoring).
 *
 * Both are optional and initialized only when their respective env vars are set,
 * so local development runs without external dependencies. Failures are swallowed.
 */

interface PostHogLike {
  init: (key: string, opts: { api_host: string; capture_pageview?: boolean }) => void;
}

const POSTHOG_KEY = import.meta.env.VITE_POSTHOG_KEY ?? '';
const POSTHOG_HOST = import.meta.env.VITE_POSTHOG_HOST ?? 'https://us.i.posthog.com';
const SENTRY_DSN = import.meta.env.VITE_SENTRY_DSN ?? '';

let initialized = false;

export function initObservability(): void {
  if (initialized) return;
  initialized = true;

  if (POSTHOG_KEY) {
    try {
      // posthog-js is loaded lazily to avoid a hard dependency in dev.
      // The specifier is held in a variable so the bundler does not try to
      // statically resolve the (optional) module at build time.
      const posthogSpec = 'posthog-js';
      import(/* @vite-ignore */ posthogSpec).then((mod: { default?: PostHogLike; init?: PostHogLike['init'] }) => {
        const posthog = (mod.default ?? mod) as PostHogLike;
        posthog.init(POSTHOG_KEY, { api_host: POSTHOG_HOST, capture_pageview: true });
      });
    } catch {
      /* analytics is best-effort */
    }
  }

  if (SENTRY_DSN) {
    try {
      const sentrySpec = '@sentry/react';
      import(/* @vite-ignore */ sentrySpec).then((mod: { init?: (opts: { dsn: string; environment?: string }) => void }) => {
        mod.init?.({ dsn: SENTRY_DSN, environment: import.meta.env.MODE });
      });
    } catch {
      /* error monitoring is best-effort */
    }
  }
}
