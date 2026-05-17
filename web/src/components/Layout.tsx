import { NavLink, useNavigate } from "react-router-dom";
import { clearToken } from "../api";
import ToastContainer from "./Toast";

const navItems = [
  { to: "/", label: "仪表盘", emoji: "🏠" },
  { to: "/subscriptions", label: "订阅列表", emoji: "📋" },
  { to: "/optimize", label: "优化中心", emoji: "💡" },
  { to: "/alerts", label: "提醒中心", emoji: "🔔" },
  { to: "/settings", label: "我的", emoji: "👤" },
];

export default function Layout({ children }: { children: React.ReactNode }) {
  const navigate = useNavigate();
  const logout = () => { clearToken(); navigate("/login"); };

  return (
    <><ToastContainer /><div className="flex h-screen bg-gray-50">
      <nav className="w-56 bg-white border-r border-gray-200 flex flex-col">
        <div className="p-5 text-xl font-bold text-indigo-600">SubsAI</div>
        <div className="flex-1 space-y-0.5 px-3">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${
                  isActive ? "bg-indigo-50 text-indigo-700 font-medium" : "text-gray-600 hover:bg-gray-100"
                }`
              }
            >
              <span>{item.emoji}</span>
              {item.label}
            </NavLink>
          ))}
        </div>
        <button onClick={logout} className="m-3 px-3 py-2 text-sm text-gray-500 hover:text-red-600 text-left">
          退出登录
        </button>
      </nav>
      <main className="flex-1 overflow-auto p-6">{children}</main>
    </div></>
  );
}
