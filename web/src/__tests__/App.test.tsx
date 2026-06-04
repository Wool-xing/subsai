import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "../App";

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

describe("App routing", () => {
  it("redirects to /login when no token", () => {
    localStorage.clear();
    render(
      <MemoryRouter initialEntries={["/"]}>
        <App />
      </MemoryRouter>
    );
    // Should redirect to /login
    expect(screen.queryByText(/登录|Login/)).toBeTruthy();
  });

  it("renders legal pages without auth", () => {
    localStorage.clear();
    render(
      <MemoryRouter initialEntries={["/privacy"]}>
        <App />
      </MemoryRouter>
    );
    // Privacy policy should be accessible; redirects to login since no token
    expect(screen.queryByText(/隐私政策|Privacy Policy/)).toBeTruthy();
  });
});
