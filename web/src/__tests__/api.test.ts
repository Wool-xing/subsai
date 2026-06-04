import { describe, it, expect } from "vitest";
import { setToken, clearToken, auth, subscriptions, bills, alerts } from "../api";

describe("API client", () => {
  it("setToken stores in localStorage", () => {
    setToken("test-token");
    expect(localStorage.getItem("access_token")).toBe("test-token");
  });

  it("clearToken removes from localStorage", () => {
    setToken("test-token");
    clearToken();
    expect(localStorage.getItem("access_token")).toBeNull();
  });

  it("auth.login calls correct endpoint", async () => {
    const spy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve({ access_token: "tok" }),
    } as Response);
    await auth.login({ phone: "13800138000", password: "pass1234" });
    expect(spy).toHaveBeenCalledWith(
      "/api/auth/login",
      expect.objectContaining({ method: "POST" })
    );
    spy.mockRestore();
  });

  it("subscriptions.list calls correct endpoint", async () => {
    const spy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve({ items: [] }),
    } as Response);
    setToken("tok");
    await subscriptions.list();
    expect(spy).toHaveBeenCalledWith(
      "/api/subscriptions/",
      expect.objectContaining({ headers: expect.objectContaining({ Authorization: "Bearer tok" }) })
    );
    spy.mockRestore();
  });
});
