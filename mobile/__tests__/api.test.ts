import { API_BASE } from "../src/services/config";

describe("API config", () => {
  it("defines API_BASE as a string", () => {
    expect(typeof API_BASE).toBe("string");
    expect(API_BASE.length).toBeGreaterThan(0);
  });

  it("API_BASE is a valid URL", () => {
    expect(() => new URL(API_BASE)).not.toThrow();
  });
});
