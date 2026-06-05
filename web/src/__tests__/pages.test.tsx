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

vi.mock("../hooks/useCurrency", () => ({
  useCurrency: () => ({
    format: (v: number) => (v != null ? `¥${v.toFixed(2)}` : "—"),
    currency: "CNY",
  }),
}));

vi.mock("../components/Toast", () => ({
  showToast: vi.fn(),
  default: () => null,
}));

// Mock Recharts ResponsiveContainer (needs width context that jsdom lacks)
vi.mock("recharts", () => {
  const React = require("react");
  return {
    LineChart: ({ children }: any) => React.createElement("div", { "data-testid": "line-chart" }, children),
    Line: () => React.createElement("div"),
    XAxis: () => React.createElement("div"),
    YAxis: () => React.createElement("div"),
    CartesianGrid: () => React.createElement("div"),
    Tooltip: () => React.createElement("div"),
    ResponsiveContainer: ({ children }: any) => React.createElement("div", null, children),
  };
});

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

beforeEach(() => {
  localStorageMock.clear();
});

// ============================================================
// Dashboard page tests
// ============================================================
import Dashboard from "../pages/Dashboard";

const mockDashboardData = {
  active_subscriptions: 5,
  monthly_spend: 299.00,
  yearly_projection: 3588.00,
  next_month_estimate: 320.00,
  monthly_trend: { "2026-01": 250, "2026-02": 280, "2026-03": 299 },
  subscriptions: [
    { id: "1", merchant_name: "Netflix", amount: 15.99, billing_cycle: "monthly", next_billing_date: "2026-04-01", status: "active" },
    { id: "2", merchant_name: "Spotify", amount: 9.99, billing_cycle: "monthly", next_billing_date: "2026-04-05", status: "active" },
  ],
  optimizations: [
    { id: "opt1", title: "降级Netflix方案", description: "标准→基础可省¥8/月", potential_savings: 96, suggestion_type: "downgrade" },
  ],
  unread_alerts: 2,
  potential_savings: 300.00,
};

function mockFetchForDashboard(dashData: any, incomeData = { monthly_total: 5000 }) {
  return vi.spyOn(globalThis, "fetch").mockImplementation((url: any) => {
    const urlStr = String(url);
    return Promise.resolve({
      ok: true,
      json: () => Promise.resolve(urlStr.includes("/income/") ? incomeData : dashData),
    } as Response);
  });
}

describe("Dashboard page", () => {
  it("renders loading skeleton initially", () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(() => new Promise(() => {}));

    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>
    );

    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);

    vi.restoreAllMocks();
  });

  it("renders dashboard with data", async () => {
    localStorageMock.setItem("access_token", "test-token");
    mockFetchForDashboard(mockDashboardData);

    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("dashboard.title")).toBeTruthy();
    }, { timeout: 5000 });

    expect(screen.getByText("5")).toBeTruthy();

    vi.restoreAllMocks();
  });

  it("renders empty state when no subscriptions", async () => {
    localStorageMock.setItem("access_token", "test-token");
    mockFetchForDashboard({
      ...mockDashboardData,
      active_subscriptions: 0,
      subscriptions: [],
      optimizations: [],
      monthly_trend: {},
    }, { monthly_total: 0 });

    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("dashboard.emptyTitle")).toBeTruthy();
    }, { timeout: 5000 });

    vi.restoreAllMocks();
  });

  it("renders optimization suggestions", async () => {
    localStorageMock.setItem("access_token", "test-token");
    mockFetchForDashboard(mockDashboardData);

    render(
      <MemoryRouter>
        <Dashboard />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("降级Netflix方案")).toBeTruthy();
    }, { timeout: 5000 });

    vi.restoreAllMocks();
  });
});

// ============================================================
// SubscriptionList page tests
// ============================================================
import SubscriptionList from "../pages/SubscriptionList";

const mockSubs = [
  { id: "s1", merchant_name: "Netflix", amount: 15.99, billing_cycle: "monthly", status: "active", payment_method: "支付宝", next_billing_date: "2026-04-01", confidence: 0.95 },
  { id: "s2", merchant_name: "Notion", amount: 10.00, billing_cycle: "monthly", status: "active", payment_method: "微信", next_billing_date: "2026-04-15", confidence: 0.85 },
];

describe("SubscriptionList page", () => {
  it("renders subscription list with items", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockSubs),
    } as Response);

    render(
      <MemoryRouter>
        <SubscriptionList />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("Netflix")).toBeTruthy();
    });

    expect(screen.getByText("Notion")).toBeTruthy();

    vi.restoreAllMocks();
  });

  it("renders tabs for status filtering", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve([]),
    } as Response);

    render(
      <MemoryRouter>
        <SubscriptionList />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("subscriptions.active")).toBeTruthy();
    });

    expect(screen.getByText("subscriptions.paused")).toBeTruthy();
    expect(screen.getByText("subscriptions.cancelledTab")).toBeTruthy();

    vi.restoreAllMocks();
  });

  it("renders empty state when no subscriptions", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve([]),
    } as Response);

    render(
      <MemoryRouter>
        <SubscriptionList />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("subscriptions.emptyActive")).toBeTruthy();
    });

    vi.restoreAllMocks();
  });

  it("toggles bill import textarea", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve([]),
    } as Response);

    render(
      <MemoryRouter>
        <SubscriptionList />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("subscriptions.emptyActive")).toBeTruthy();
    });

    fireEvent.click(screen.getByText("subscriptions.pasteBill"));
    expect(screen.getByPlaceholderText("subscriptions.pastePlaceholder")).toBeTruthy();

    fireEvent.click(screen.getByText("subscriptions.collapse"));
    await waitFor(() => {
      expect(screen.queryByPlaceholderText("subscriptions.pastePlaceholder")).toBeNull();
    });

    vi.restoreAllMocks();
  });

  it("switches tabs and re-fetches", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue({
      ok: true,
      json: () => Promise.resolve([]),
    } as Response);

    render(
      <MemoryRouter>
        <SubscriptionList />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("subscriptions.emptyActive")).toBeTruthy();
    });

    fireEvent.click(screen.getByText("subscriptions.paused"));
    await waitFor(() => {
      expect(screen.getByText("subscriptions.emptyPaused")).toBeTruthy();
    });

    vi.restoreAllMocks();
  });
});
