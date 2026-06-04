import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { bills, optimization, income } from "../api";
import { showToast } from "../components/Toast";
import { DashboardSkeleton } from "../components/Skeleton";
import { useCurrency } from "../hooks/useCurrency";

interface Sub {
  id: string;
  merchant_name: string;
  amount: number;
  billing_cycle: string;
  next_billing_date: string | null;
  status: string;
}

interface Optimization {
  id: string;
  title: string;
  description: string;
  potential_savings: number;
  suggestion_type: string;
}

interface DashData {
  active_subscriptions: number;
  monthly_spend: number;
  yearly_projection: number;
  next_month_estimate: number;
  monthly_trend: Record<string, number>;
  subscriptions: Sub[];
  optimizations: Optimization[];
  unread_alerts: number;
  potential_savings: number;
}

export default function Dashboard() {
  const { t } = useTranslation();
  const { format } = useCurrency();
  const [data, setData] = useState<DashData | null>(null);
  const [incomeData, setIncomeData] = useState<{ monthly_total: number } | null>(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);

  const cycleLabel: Record<string, string> = {
    monthly: t("cycle.monthly"),
    yearly: t("cycle.yearly"),
    weekly: t("cycle.weekly"),
    quarterly: t("cycle.quarterly"),
  };

  const fetchData = () => {
    Promise.all([
      bills.dashboard().then(setData),
      income.dashboard().then(setIncomeData).catch(() => {}),
    ]).finally(() => setLoading(false));
  };

  useEffect(() => { fetchData(); }, []);

  const runOptimization = async () => {
    setAnalyzing(true);
    try {
      await optimization.run();
      showToast("success", t("dashboard.toast.optimizationComplete"));
      fetchData();
    } catch {
      showToast("error", t("dashboard.toast.optimizationFailed"));
    } finally {
      setAnalyzing(false);
    }
  };

  const dismissOpt = async (id: string) => {
    try {
      await fetch(`/api/optimization/${id}/dismiss`, { method: "PUT", headers: { Authorization: `Bearer ${localStorage.getItem("access_token")}` } });
      showToast("info", t("dashboard.toast.dismissed"));
      fetchData();
    } catch { showToast("error", t("dashboard.toast.operationFailed")); }
  };

  const applyOpt = async (id: string) => {
    try {
      const res = await fetch(`/api/optimization/${id}/apply`, { method: "PUT", headers: { Authorization: `Bearer ${localStorage.getItem("access_token")}`, "Content-Type": "application/json" } });
      const json = await res.json();
      showToast("success", json.message || t("dashboard.toast.applied"));
      fetchData();
    } catch { showToast("error", t("dashboard.toast.operationFailed")); }
  };

  if (loading) return <DashboardSkeleton />;

  if (!data) return null;

  const trendData = Object.entries(data.monthly_trend || {})
    .map(([month, amount]) => ({ month, amount }))
    .sort((a, b) => a.month.localeCompare(b.month));

  const isEmpty = data.active_subscriptions === 0;

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">{t("dashboard.title")}</h2>
          <p className="text-sm text-gray-400 mt-0.5">{t("dashboard.subtitle")}</p>
        </div>
        <button
          onClick={runOptimization}
          disabled={analyzing || isEmpty}
          className="px-4 py-2 bg-violet-600 text-white text-sm rounded-lg hover:bg-violet-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {analyzing ? t("dashboard.analyzing") : t("dashboard.aiOptimize")}
        </button>
      </div>

      {isEmpty ? (
        <div className="bg-white rounded-xl border border-gray-100 p-12 text-center">
          <div className="text-5xl mb-4">📊</div>
          <h3 className="text-lg font-semibold text-gray-700 mb-2">{t("dashboard.emptyTitle")}</h3>
          <p className="text-sm text-gray-400 mb-6">{t("dashboard.emptyDesc")}</p>
          <div className="flex gap-3 justify-center">
            <Link to="/subscriptions" className="px-5 py-2.5 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors">
              {t("dashboard.emptyAction")}
            </Link>
          </div>
        </div>
      ) : (
        <>
          {/* KPI Cards */}
          <div className="grid grid-cols-4 gap-4 mb-4">
            <div className="bg-white rounded-xl border border-gray-100 p-5">
              <p className="text-sm text-gray-500">{t("dashboard.activeSubscriptions")}</p>
              <p className="text-3xl font-bold text-gray-800 mt-1">{data.active_subscriptions}</p>
              <p className="text-xs text-gray-400 mt-1">{t("dashboard.unitCount")}</p>
            </div>
            <div className="bg-white rounded-xl border border-gray-100 p-5">
              <p className="text-sm text-gray-500">{t("dashboard.monthlySpend")}</p>
              <p className="text-3xl font-bold text-indigo-600 mt-1">{format(data.monthly_spend)}</p>
              <p className="text-xs text-gray-400 mt-1">{t("dashboard.unitMonth")}</p>
            </div>
            <div className="bg-white rounded-xl border border-gray-100 p-5">
              <p className="text-sm text-gray-500">{t("dashboard.nextMonthEstimate")}</p>
              <p className="text-3xl font-bold text-amber-600 mt-1">{format(data.next_month_estimate)}</p>
              <p className="text-xs text-gray-400 mt-1">
                {data.next_month_estimate > data.monthly_spend ? t("dashboard.withAnnualPayment") : t("dashboard.unitMonth")}
              </p>
            </div>
            <div className="bg-white rounded-xl border border-gray-100 p-5">
              <p className="text-sm text-gray-500">{t("dashboard.potentialSavings")}</p>
              <p className="text-3xl font-bold text-green-600 mt-1">{format(data.potential_savings)}</p>
              <p className="text-xs text-gray-400 mt-1">{t("dashboard.unitYear")}</p>
            </div>
          </div>

          {/* Income + Net cards */}
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div className="bg-white rounded-xl border border-emerald-200 p-5">
              <p className="text-sm text-gray-500">月收入</p>
              <p className="text-3xl font-bold text-emerald-600 mt-1">
                {incomeData ? format(incomeData.monthly_total) : "—"}
              </p>
              <p className="text-xs text-gray-400 mt-1">多平台聚合</p>
            </div>
            <div className="bg-white rounded-xl border border-violet-200 p-5">
              <p className="text-sm text-gray-500">月度净收入</p>
              <p className="text-3xl font-bold text-violet-600 mt-1">
                {incomeData ? format(incomeData.monthly_total - data.monthly_spend) : "—"}
              </p>
              <p className="text-xs text-gray-400 mt-1">收入 − 订阅支出</p>
            </div>
          </div>

          {/* Trend Chart */}
          {trendData.length > 0 && (
            <div className="bg-white rounded-xl border border-gray-100 p-5 mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-4">{t("dashboard.trendTitle")}</h3>
              <ResponsiveContainer width="100%" height={220}>
                <LineChart data={trendData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip formatter={(v) => [`${format(Number(v))}`, t("dashboard.spend")]} />
                  <Line type="monotone" dataKey="amount" stroke="#6366f1" strokeWidth={2} dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}

          <div className="grid grid-cols-2 gap-6">
            {/* Optimization Suggestions */}
            <div className="bg-white rounded-xl border border-gray-100 p-5">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-sm font-medium text-gray-700">
                  {t("dashboard.optimizationTitle")}
                  {data.optimizations.length > 0 && (
                    <span className="ml-2 text-xs text-gray-400 font-normal">{t("dashboard.optimizationNItems", { n: data.optimizations.length })}</span>
                  )}
                </h3>
                <Link to="/optimize" className="text-xs text-indigo-600 hover:text-indigo-800">{t("dashboard.viewAll")}</Link>
              </div>
              {data.optimizations.length === 0 ? (
                <p className="text-sm text-gray-400 text-center py-4">{t("dashboard.optimizationEmpty")}</p>
              ) : (
                <div className="space-y-3">
                  {data.optimizations.slice(0, 3).map((opt) => (
                    <div key={opt.id} className="p-3 bg-amber-50 rounded-lg">
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <p className="text-sm font-medium text-gray-800">{opt.title}</p>
                          <p className="text-xs text-gray-500 mt-1">{opt.description}</p>
                          {opt.potential_savings > 0 && (
                            <p className="text-xs text-green-600 mt-1 font-medium">{t("dashboard.saveEstimate", { amount: format(opt.potential_savings) })}</p>
                          )}
                        </div>
                      </div>
                      <div className="flex gap-2 mt-2">
                        <button
                          onClick={() => applyOpt(opt.id)}
                          className="px-3 py-1 bg-green-600 text-white text-xs rounded-md hover:bg-green-700 transition-colors"
                        >
                          {t("dashboard.apply")}
                        </button>
                        <button
                          onClick={() => dismissOpt(opt.id)}
                          className="px-3 py-1 bg-gray-200 text-gray-600 text-xs rounded-md hover:bg-gray-300 transition-colors"
                        >
                          {t("dashboard.dismiss")}
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Recent Subscriptions */}
            <div className="bg-white rounded-xl border border-gray-100 p-5">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-sm font-medium text-gray-700">{t("dashboard.recentSubscriptions")}</h3>
                <Link to="/subscriptions" className="text-xs text-indigo-600 hover:text-indigo-800">
                  {t("dashboard.viewAll")}
                </Link>
              </div>
              {data.subscriptions.length === 0 ? (
                <p className="text-sm text-gray-400 text-center py-4">{t("dashboard.noSubscriptions")}</p>
              ) : (
                <div className="space-y-1">
                  {data.subscriptions.slice(0, 5).map((sub) => (
                    <Link
                      key={sub.id}
                      to={`/subscriptions/${sub.id}`}
                      className="flex items-center justify-between py-2.5 border-b border-gray-50 last:border-0 hover:bg-gray-50 -mx-2 px-2 rounded transition-colors"
                    >
                      <div>
                        <p className="text-sm font-medium text-gray-800">{sub.merchant_name}</p>
                        <p className="text-xs text-gray-400">
                          {cycleLabel[sub.billing_cycle] || sub.billing_cycle}
                          {sub.next_billing_date ? ` · ${t("dashboard.nextBilling", { date: sub.next_billing_date })}` : ""}
                        </p>
                      </div>
                      <p className="text-sm font-semibold text-gray-700">{format(sub.amount)}</p>
                    </Link>
                  ))}
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
