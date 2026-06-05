import { setToken, clearToken, auth, subscriptions, bills, alerts } from "../src/services/api";

// Mock AsyncStorage
jest.mock("@react-native-async-storage/async-storage", () => {
  let store: Record<string, string> = {};
  return {
    getItem: jest.fn((key: string) => Promise.resolve(store[key] ?? null)),
    setItem: jest.fn((key: string, value: string) => {
      store[key] = value;
      return Promise.resolve();
    }),
    removeItem: jest.fn((key: string) => {
      delete store[key];
      return Promise.resolve();
    }),
    clear: () => { store = {}; },
    __clearStore: () => { store = {}; },
  };
});

// Mock axios
const mockAxios = {
  get: jest.fn(),
  post: jest.fn(),
  put: jest.fn(),
  delete: jest.fn(),
  create: jest.fn(() => mockAxios),
};

jest.mock("axios", () => mockAxios);

import AsyncStorage from "@react-native-async-storage/async-storage";

beforeEach(() => {
  jest.clearAllMocks();
  (AsyncStorage as any).__clearStore();
});

describe("API service", () => {
  describe("setToken / clearToken", () => {
    it("setToken stores token in AsyncStorage", async () => {
      await setToken("test-token-123");
      expect(AsyncStorage.setItem).toHaveBeenCalledWith("token", "test-token-123");
    });

    it("clearToken removes token from AsyncStorage", async () => {
      await setToken("test-token-123");
      await clearToken();
      expect(AsyncStorage.removeItem).toHaveBeenCalledWith("token");
    });
  });

  describe("auth", () => {
    it("auth.login calls POST /auth/login", async () => {
      mockAxios.post.mockResolvedValueOnce({ data: { access_token: "tok" } });
      await auth.login({ phone: "13800138000", password: "pass1234" });
      expect(mockAxios.post).toHaveBeenCalledWith("/auth/login", { phone: "13800138000", password: "pass1234" });
    });

    it("auth.register calls POST /auth/register", async () => {
      mockAxios.post.mockResolvedValueOnce({ data: {} });
      await auth.register({ phone: "13800138000", password: "pass1234" });
      expect(mockAxios.post).toHaveBeenCalledWith("/auth/register", { phone: "13800138000", password: "pass1234" });
    });
  });

  describe("subscriptions", () => {
    it("subscriptions.list calls GET /subscriptions/", async () => {
      mockAxios.get.mockResolvedValueOnce({ data: { items: [] } });
      await subscriptions.list();
      expect(mockAxios.get).toHaveBeenCalledWith("/subscriptions/", { params: {} });
    });

    it("subscriptions.list with status filter", async () => {
      mockAxios.get.mockResolvedValueOnce({ data: { items: [] } });
      await subscriptions.list("active");
      expect(mockAxios.get).toHaveBeenCalledWith("/subscriptions/", { params: { status: "active" } });
    });

    it("subscriptions.get calls GET /subscriptions/:id", async () => {
      mockAxios.get.mockResolvedValueOnce({ data: {} });
      await subscriptions.get("sub-1");
      expect(mockAxios.get).toHaveBeenCalledWith("/subscriptions/sub-1");
    });

    it("subscriptions.cancel calls DELETE /subscriptions/:id", async () => {
      mockAxios.delete.mockResolvedValueOnce({ data: {} });
      await subscriptions.cancel("sub-1");
      expect(mockAxios.delete).toHaveBeenCalledWith("/subscriptions/sub-1");
    });
  });

  describe("alerts", () => {
    it("alerts.list calls GET /alerts/", async () => {
      mockAxios.get.mockResolvedValueOnce({ data: [] });
      await alerts.list();
      expect(mockAxios.get).toHaveBeenCalledWith("/alerts/");
    });

    it("alerts.markRead calls PUT /alerts/:id/read", async () => {
      mockAxios.put.mockResolvedValueOnce({ data: {} });
      await alerts.markRead("alert-1");
      expect(mockAxios.put).toHaveBeenCalledWith("/alerts/alert-1/read");
    });
  });
});
