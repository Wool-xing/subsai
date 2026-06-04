import { NavLink, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { clearToken } from "../api";
import ToastContainer from "./Toast";

export default function Layout({ children }: { children: React.ReactNode }) {
  const navigate = useNavigate();
  const { t } = useTranslation();
  const logout = () => { clearToken(); navigate("/login"); };

  const navItems = [
    { to: "/", label: t("nav.dashboard"), emoji: "🏠" },
    { to: "/income", label: t("nav.income"), emoji: "💰" },
    { to: "/subscriptions", label: t("nav.subscriptions"), emoji: "📋" },
    { to: "/tax", label: t("nav.tax"), emoji: "📊" },
    { to: "/insurance", label: t("nav.insurance"), emoji: "🛡️" },
    { to: "/optimize", label: t("nav.optimize"), emoji: "💡" },
    { to: "/alerts", label: t("nav.alerts"), emoji: "🔔" },
    { to: "/settings", label: t("nav.settings"), emoji: "👤" },
  ];

  return (
    <><ToastContainer /><div className="flex h-screen bg-gray-50">
      <nav className="w-56 bg-white border-r border-gray-200 flex flex-col" role="navigation" aria-label="Main navigation">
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
          {t("common.logout")}
        </button>
      </nav>
      <main className="flex-1 overflow-auto p-6" role="main">{children}</main>
    </div></>
  );
}
