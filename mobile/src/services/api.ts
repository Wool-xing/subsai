import AsyncStorage from "@react-native-async-storage/async-storage";
import axios from "axios";

import { Platform } from "react-native";
const BASE = Platform.select({
  android: "http://10.0.2.2:8000",  // Android emulator → host machine
  ios: "http://localhost:8000",
  default: "http://localhost:8000",
});
const api = axios.create({ baseURL: BASE, timeout: 15000 });

api.interceptors.request.use(async (config) => {
  const token = await AsyncStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export async function setToken(t: string) {
  await AsyncStorage.setItem("token", t);
}

export async function clearToken() {
  await AsyncStorage.removeItem("token");
}

export const auth = {
  register: (data: { phone: string; password: string }) => api.post("/auth/register", data),
  login: (data: { phone: string; password: string }) => api.post("/auth/login", data),
};

export const subscriptions = {
  list: (status?: string) => api.get("/subscriptions/", { params: status ? { status } : {} }),
  get: (id: string) => api.get(`/subscriptions/${id}`),
  create: (data: any) => api.post("/subscriptions/", data),
  update: (id: string, data: any) => api.put(`/subscriptions/${id}`, data),
  cancel: (id: string) => api.delete(`/subscriptions/${id}`),
};

export const bills = {
  import: (sourceType: string, fileUri: string) => {
    const fd = new FormData();
    fd.append("source_type", sourceType);
    fd.append("file", { uri: fileUri, type: "text/csv", name: "bill.csv" } as any);
    return api.post("/bills/import", fd, { headers: { "Content-Type": "multipart/form-data" } });
  },
  dashboard: () => api.get("/bills/dashboard"),
};

export const alerts = {
  list: () => api.get("/alerts/"),
  markRead: (id: string) => api.put(`/alerts/${id}/read`),
};

export default api;
