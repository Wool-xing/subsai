// Sentry crash reporting — optional, only activates when VITE_SENTRY_DSN is set.
// Install: npm install @sentry/react
// Without the package or DSN, all calls are silent no-ops.

const SENTRY_DSN = import.meta.env.VITE_SENTRY_DSN as string | undefined;

let sentryModule: any = null;
let loadAttempted = false;

async function loadSentry(): Promise<any> {
  if (loadAttempted) return sentryModule;
  loadAttempted = true;
  if (!SENTRY_DSN) return null;
  try {
    // Dynamic import via runtime string to avoid Vite static analysis
    sentryModule = await (new Function("m", "return import(m)") as any)("@sentry/react");
    sentryModule.init({
      dsn: SENTRY_DSN,
      integrations: [sentryModule.browserTracingIntegration()],
      tracesSampleRate: import.meta.env.PROD ? 0.1 : 1.0,
      environment: import.meta.env.MODE,
    });
    return sentryModule;
  } catch {
    return null;
  }
}

export async function initSentry() {
  await loadSentry();
}

export async function captureError(error: Error, context?: Record<string, unknown>) {
  const S = await loadSentry();
  if (S) {
    S.captureException(error, { extra: context });
  }
}
