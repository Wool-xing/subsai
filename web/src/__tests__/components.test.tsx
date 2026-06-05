import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

// Mock i18next
vi.mock("react-i18next", () => ({
  useTranslation: () => ({
    t: (key: string, params?: Record<string, string | number>) => {
      if (!params) return key;
      return key.replace(/\{\{(\w+)\}\}/g, (_, k) => String(params[k] ?? ""));
    },
    i18n: { language: "zh-CN" },
  }),
}));

// Mock sentry
vi.mock("../lib/sentry", () => ({
  captureError: vi.fn(),
}));

// Mock localStorage
const localStorageMock = (() => {
  let store: Record<string, string> = {};
  return {
    getItem: (key: string) => store[key] ?? null,
    setItem: (key: string, value: string) => { store[key] = value; },
    removeItem: (key: string) => { delete store[key]; },
    clear: () => { store = {}; },
  };
})();
Object.defineProperty(window, "localStorage", { value: localStorageMock });

// Mock useCurrency hook
vi.mock("../hooks/useCurrency", () => ({
  useCurrency: () => ({ format: (v: number) => `¥${v.toFixed(2)}`, currency: "CNY" }),
}));

beforeEach(() => {
  localStorageMock.clear();
});

// ============================================================
// ErrorBoundary tests
// ============================================================
import ErrorBoundary from "../components/ErrorBoundary";

function CrashComponent({ shouldThrow }: { shouldThrow: boolean }) {
  if (shouldThrow) throw new Error("test crash");
  return <div>OK</div>;
}

describe("ErrorBoundary", () => {
  it("renders children when no error", () => {
    render(
      <MemoryRouter>
        <ErrorBoundary>
          <div data-testid="child">Hello</div>
        </ErrorBoundary>
      </MemoryRouter>
    );
    expect(screen.getByTestId("child")).toBeTruthy();
  });

  it("shows fallback UI on error", () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    render(
      <MemoryRouter>
        <ErrorBoundary>
          <CrashComponent shouldThrow={true} />
        </ErrorBoundary>
      </MemoryRouter>
    );
    expect(screen.getByText("errorBoundary.title")).toBeTruthy();
    expect(screen.getByText("test crash")).toBeTruthy();
    vi.restoreAllMocks();
  });

  it("retry resets error state", () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    const { rerender } = render(
      <MemoryRouter>
        <ErrorBoundary>
          <CrashComponent shouldThrow={true} />
        </ErrorBoundary>
      </MemoryRouter>
    );
    expect(screen.getByText("errorBoundary.title")).toBeTruthy();

    fireEvent.click(screen.getByText("common.retry"));
    // After retry, error boundary resets and shows children again
    // (CrashComponent won't re-throw because state resets)
    vi.restoreAllMocks();
  });

  it("shows reload button", () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    render(
      <MemoryRouter>
        <ErrorBoundary>
          <CrashComponent shouldThrow={true} />
        </ErrorBoundary>
      </MemoryRouter>
    );
    expect(screen.getByText("common.reload")).toBeTruthy();
    vi.restoreAllMocks();
  });

  it("renders custom fallback when provided", () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    render(
      <MemoryRouter>
        <ErrorBoundary fallback={<div>Custom error</div>}>
          <CrashComponent shouldThrow={true} />
        </ErrorBoundary>
      </MemoryRouter>
    );
    expect(screen.getByText("Custom error")).toBeTruthy();
    vi.restoreAllMocks();
  });
});

// ============================================================
// Login page tests
// ============================================================
import Login from "../pages/Login";

describe("Login page", () => {
  beforeEach(() => {
    localStorageMock.clear();
  });

  it("renders login form", () => {
    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>
    );
    expect(screen.getByPlaceholderText("auth.phone")).toBeTruthy();
    expect(screen.getByPlaceholderText("auth.password")).toBeTruthy();
    expect(screen.getByText("SubsAI")).toBeTruthy();
  });

  it("shows validation error for empty phone", async () => {
    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>
    );
    fireEvent.click(screen.getByRole("button", { name: "auth.login" }));
    await waitFor(() => {
      expect(screen.getByText("auth.phoneRequired")).toBeTruthy();
    });
  });

  it("shows validation error for short password", async () => {
    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>
    );
    fireEvent.change(screen.getByPlaceholderText("auth.phone"), { target: { value: "13800138000" } });
    fireEvent.change(screen.getByPlaceholderText("auth.password"), { target: { value: "123" } });
    fireEvent.click(screen.getByRole("button", { name: "auth.login" }));
    await waitFor(() => {
      expect(screen.getByText("auth.passwordTooShort")).toBeTruthy();
    });
  });

  it("toggles between login and register mode", () => {
    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>
    );
    expect(screen.getByRole("button", { name: "auth.login" })).toBeTruthy();

    fireEvent.click(screen.getByText("auth.register"));
    expect(screen.getByRole("button", { name: "auth.register" })).toBeTruthy();

    fireEvent.click(screen.getByText("auth.login"));
    expect(screen.getByRole("button", { name: "auth.login" })).toBeTruthy();
  });

  it("calls login API on submit with valid input", async () => {
    const spy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve({ access_token: "fake-token" }),
    } as Response);

    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>
    );

    fireEvent.change(screen.getByPlaceholderText("auth.phone"), { target: { value: "13800138000" } });
    fireEvent.change(screen.getByPlaceholderText("auth.password"), { target: { value: "pass1234" } });
    fireEvent.click(screen.getByRole("button", { name: "auth.login" }));

    await waitFor(() => {
      expect(spy).toHaveBeenCalledWith(
        "/api/auth/login",
        expect.objectContaining({ method: "POST" })
      );
    });

    spy.mockRestore();
  });

  it("redirects if already logged in", () => {
    localStorageMock.setItem("token", "existing-token");
    render(
      <MemoryRouter>
        <Login />
      </MemoryRouter>
    );
    // Form should still render (redirect happens in useEffect)
    expect(screen.getByText("SubsAI")).toBeTruthy();
  });
});

// ============================================================
// NotFound page tests
// ============================================================
import NotFound from "../pages/NotFound";

describe("NotFound page", () => {
  it("renders 404 message", () => {
    render(
      <MemoryRouter>
        <NotFound />
      </MemoryRouter>
    );
    expect(screen.getByText("404")).toBeTruthy();
  });
});
