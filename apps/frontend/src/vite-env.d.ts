/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_POSTHOG_KEY?: string;
  readonly VITE_POSTHOG_HOST?: string;
  readonly VITE_SENTRY_DSN?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

// Optional observability dependencies are lazy-loaded and may not be installed.
declare module 'posthog-js' {
  const posthog: {
    init: (key: string, options?: Record<string, unknown>) => void;
    capture: (event: string, props?: Record<string, unknown>) => void;
  };
  export default posthog;
}

declare module '@sentry/react' {
  export function init(options: Record<string, unknown>): void;
  export function captureException(error: unknown): void;
}
