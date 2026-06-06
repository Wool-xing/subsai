import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { auth, setToken } from "../api";

export default function Login() {
  const { t } = useTranslation();
  const token = localStorage.getItem("token");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [isRegister, setIsRegister] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    if (token) navigate("/", { replace: true });
  }, [token, navigate]);

  const [loading, setLoading] = useState(false);
  const validate = (): string | null => {
    if (!phone.trim()) return t("auth.phoneRequired");
    if (phone.trim().length < 6 && phone.trim() !== "admin") return t("auth.phoneInvalid");
    if (!password) return t("auth.passwordRequired");
    if (password.length < 6) return t("auth.passwordTooShort");
    return null;
  };
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setError("");
    const msg = validate(); if (msg) { setError(msg); return; }
    setLoading(true);
    try {
      const fn = isRegister ? auth.register : auth.login;
      const res = await fn({ phone: phone.trim(), password });
      setToken(res.access_token); navigate("/");
    } catch (err: any) { setError(err.message || t("auth.operationFailed")); }
    finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <form onSubmit={submit} className="bg-white p-8 rounded-xl shadow-sm border border-gray-200 w-96">
        <h1 className="text-2xl font-bold text-center mb-6">SubsAI</h1>
        {error && <div className="bg-red-50 text-red-600 p-3 rounded-lg mb-4 text-sm">{error}</div>}
        <input
          type="text" placeholder={t("auth.phone")} value={phone}
          onChange={e => setPhone(e.target.value)}
          className="w-full border border-gray-300 rounded-lg px-3 py-2.5 mb-3 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />
        <input
          type="password" placeholder={t("auth.password")} value={password}
          onChange={e => setPassword(e.target.value)}
          className="w-full border border-gray-300 rounded-lg px-3 py-2.5 mb-4 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />
        <button type="submit" disabled={loading} className="w-full bg-indigo-600 text-white py-2.5 rounded-lg font-medium hover:bg-indigo-700 transition-colors disabled:opacity-50">
          {loading ? t("auth.loggingIn") : isRegister ? t("auth.register") : t("auth.login")}
        </button>
        <p className="text-center text-sm text-gray-500 mt-4">
          {isRegister ? t("auth.loginPrompt") : t("auth.registerPrompt")}
          <button type="button" onClick={() => setIsRegister(!isRegister)} className="text-indigo-600 ml-1">
            {isRegister ? t("auth.login") : t("auth.register")}
          </button>
        </p>
      </form>
    </div>
  );
}
