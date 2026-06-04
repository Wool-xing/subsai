// Sentry initialization for crash reporting.
// Set VITE_SENTRY_DSN in your environment to enable.
// Without DSN, this is a no-op — no errors sent anywhere.

const SENTRY_DSN = import.meta.env.VITE_SENTRY_DSN as string | undefined;

let sentryInitialized = false;

export async function initSentry() {
  if (!SENTRY_DSN || sentryInitialized) return;
  try {
    const Sentry = await import("@sentry/react");
    Sentry.init({
      dsn: SENTRY_DSN,
      integrations: [Sentry.browserTracingIntegration()],
      tracesSampleRate: import.meta.env.PROD ? 0.1 : 1.0,
      environment: import.meta.env.MODE,
    });
    sentryInitialized = true;
  } catch {
    // @sentry/react not installed — skip silently
  }
}

export function captureError(error: Error, context?: Record<string, unknown>) {
  if (!SENTRY_DSN) return;
  import("@sentry/react").then((Sentry) => {
    Sentry.captureException(error, { extra: context });
  }).catch(() => {});
}
