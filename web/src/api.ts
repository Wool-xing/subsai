const BASE = "/api";

let token = localStorage.getItem("access_token") || "";

export function setToken(t: string) {
  token = t;
  localStorage.setItem("access_token", t);
}

export function clearToken() {
  token = "";
  localStorage.removeItem("access_token");
}

async function request(path: string, opts: RequestInit = {}) {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(opts.headers as Record<string, string>),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(`${BASE}${path}`, { ...opts, headers });
  if (res.status === 401) {
    clearToken();
    window.dispatchEvent(new CustomEvent("auth:logout"));
    return;
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

// Auth
export const auth = {
  register: (data: { phone: string; password: string }) =>
    request("/auth/register", { method: "POST", body: JSON.stringify(data) }),
  login: (data: { phone: string; password: string }) =>
    request("/auth/login", { method: "POST", body: JSON.stringify(data) }),
  logout: () => request("/auth/logout", { method: "POST" }).finally(() => { clearToken(); window.dispatchEvent(new CustomEvent("auth:logout")); }),
};

// Subscriptions
export const subscriptions = {
  list: (status?: string) =>
    request(`/subscriptions/${status ? `?status=${status}` : ""}`)
      .then((r: any) => r.items || r),
  get: (id: string) => request(`/subscriptions/${id}`),
  create: (data: any) =>
    request("/subscriptions/", { method: "POST", body: JSON.stringify(data) }),
  update: (id: string, data: any) =>
    request(`/subscriptions/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  cancel: (id: string) =>
    request(`/subscriptions/${id}`, { method: "DELETE" }),
};

// Bills
export const bills = {
  connections: () => request("/bills/connections"),
  import: (sourceType: string, file: File) => {
    const fd = new FormData();
    fd.append("source_type", sourceType);
    fd.append("file", file);
    const headers: Record<string, string> = {};
    if (token) headers["Authorization"] = `Bearer ${token}`;
    return fetch(`${BASE}/bills/import`, { method: "POST", body: fd, headers }).then(r => r.json());
  },
  dashboard: () => request("/bills/dashboard"),
  parseText: (content: string, sourceType = "text") =>
    request("/bills/parse-text", { method: "POST", body: JSON.stringify({ content, source_type: sourceType }) }),
};

// Alerts
export const alerts = {
  list: () => request("/alerts/"),
  markRead: (id: string) => request(`/alerts/${id}/read`, { method: "PUT" }),
};

// AI Optimization
export const optimization = {
  run: () => request("/optimization/", { method: "POST" }),
  get: () => request("/optimization/"),
  dismiss: (id: string) => request(`/optimization/${id}/dismiss`, { method: "PUT" }),
  apply: (id: string) => request(`/optimization/${id}/apply`, { method: "PUT" }),
};
