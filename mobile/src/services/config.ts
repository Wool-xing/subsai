import { Platform } from "react-native";

const DEV_API = Platform.select({
  android: "http://10.0.2.2:8000",
  ios: "http://localhost:8000",
  default: "http://localhost:8000",
});

// Override via environment or build-time injection.
// In production (EAS Build / app store), set SUBSAI_API_URL env var.
const PROD_API = "https://api.subsai.app";

export const API_BASE = __DEV__ ? DEV_API : PROD_API;
