import { cacheGet, cacheSet, cacheClear } from "../src/services/cache";

// Mock AsyncStorage
const mockStore: Record<string, string> = {};
jest.mock("@react-native-async-storage/async-storage", () => ({
  getItem: jest.fn((key: string) => Promise.resolve(mockStore[key] ?? null)),
  setItem: jest.fn((key: string, value: string) => {
    mockStore[key] = value;
    return Promise.resolve();
  }),
  removeItem: jest.fn((key: string) => {
    delete mockStore[key];
    return Promise.resolve();
  }),
  getAllKeys: jest.fn(() => Promise.resolve(Object.keys(mockStore))),
  multiRemove: jest.fn((keys: string[]) => {
    keys.forEach((k) => delete mockStore[k]);
    return Promise.resolve();
  }),
}));

import AsyncStorage from "@react-native-async-storage/async-storage";

beforeEach(() => {
  jest.clearAllMocks();
  Object.keys(mockStore).forEach((k) => delete mockStore[k]);
});

describe("Cache service", () => {
  const key = "test-key";
  const data = { items: [1, 2, 3], total: 42 };

  it("cacheSet stores data with timestamp", async () => {
    await cacheSet(key, data);
    const raw = mockStore["subsai_cache_" + key];
    expect(raw).toBeTruthy();

    const parsed = JSON.parse(raw);
    expect(parsed.data).toEqual(data);
    expect(parsed.cachedAt).toBeGreaterThan(0);
  });

  it("cacheGet returns cached data if not expired", async () => {
    await cacheSet(key, data);
    const result = await cacheGet<typeof data>(key);
    expect(result).toEqual(data);
  });

  it("cacheGet returns null for expired cache", async () => {
    // Store with old timestamp
    const oldEntry = { data, cachedAt: Date.now() - 10 * 60 * 1000 }; // 10 min ago
    mockStore["subsai_cache_" + key] = JSON.stringify(oldEntry);

    const result = await cacheGet<typeof data>(key);
    expect(result).toBeNull();
    expect(AsyncStorage.removeItem).toHaveBeenCalledWith("subsai_cache_" + key);
  });

  it("cacheGet returns null for missing key", async () => {
    const result = await cacheGet("nonexistent");
    expect(result).toBeNull();
  });

  it("cacheClear removes cached data", async () => {
    await cacheSet(key, data);
    await cacheClear(key);
    const result = await cacheGet(key);
    expect(result).toBeNull();
  });

  it("cacheGet respects custom maxAge", async () => {
    const entry = { data, cachedAt: Date.now() - 2 * 60 * 1000 }; // 2 min ago
    mockStore["subsai_cache_" + key] = JSON.stringify(entry);

    // With 5 min maxAge (stale) → should return data
    const result = await cacheGet<typeof data>(key, 5 * 60 * 1000);
    expect(result).toEqual(data);

    // With 1 min maxAge (expired) → should return null
    const result2 = await cacheGet<typeof data>(key, 60 * 1000);
    expect(result2).toBeNull();
  });
});
