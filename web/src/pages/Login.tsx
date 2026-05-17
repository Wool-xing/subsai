import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { auth, setToken } from "../api";

export default function Login() {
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
    if (!phone.trim()) return "请输入手机号";
    if (phone.trim().length < 6) return "手机号格式不正确";
    if (!password) return "请输入密码";
    if (password.length < 6) return "密码至少6位";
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
    } catch (err: any) { setError(err.message || "操作失败，请重试"); }
    finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <form onSubmit={submit} className="bg-white p-8 rounded-xl shadow-sm border border-gray-200 w-96">
        <h1 className="text-2xl font-bold text-center mb-6">SubsAI 订阅管家</h1>
        {error && <div className="bg-red-50 text-red-600 p-3 rounded-lg mb-4 text-sm">{error}</div>}
        <input
          type="text" placeholder="手机号" value={phone}
          onChange={e => setPhone(e.target.value)}
          className="w-full border border-gray-300 rounded-lg px-3 py-2.5 mb-3 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />
        <input
          type="password" placeholder="密码" value={password}
          onChange={e => setPassword(e.target.value)}
          className="w-full border border-gray-300 rounded-lg px-3 py-2.5 mb-4 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />
        <button type="submit" disabled={loading} className="w-full bg-indigo-600 text-white py-2.5 rounded-lg font-medium hover:bg-indigo-700 transition-colors disabled:opacity-50">
          {loading ? "处理中..." : isRegister ? "注册" : "登录"}
        </button>
        <p className="text-center text-sm text-gray-500 mt-4">
          {isRegister ? "已有账号？" : "没有账号？"}
          <button type="button" onClick={() => setIsRegister(!isRegister)} className="text-indigo-600 ml-1">
            {isRegister ? "去登录" : "去注册"}
          </button>
        </p>
      </form>
    </div>
  );
}
