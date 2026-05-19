import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { subscriptions } from "../api";
import { showToast } from "../components/Toast";
import { useCurrency } from "../hooks/useCurrency";

export default function SubscriptionList() {
  const { t } = useTranslation();
  const { format } = useCurrency();
  const [subs, setSubs] = useState<any[]>([]);
  const [filter, setFilter] = useState("active");
  const [showImport, setShowImport] = useState(false);
  const [billText, setBillText] = useState("");
  const [parsing, setParsing] = useState(false);

  const cycleLabel: Record<string, string> = {
    monthly: t("cycle.monthlyPay"),
    yearly: t("cycle.yearlyPay"),
    weekly: t("cycle.weeklyPay"),
    quarterly: t("cycle.quarterlyPay"),
  };

  const fetchSubs = () => {
    subscriptions.list(filter).then(setSubs);
  };

  useEffect(() => { fetchSubs(); }, [filter]);

  const handleParseText = async () => {
    if (billText.trim().length < 10) {
      showToast("error", t("subscriptions.minCharsError"));
      return;
    }
    setParsing(true);
    try {
      const token = localStorage.getItem("access_token");
      const res = await fetch("/api/bills/parse-text", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ content: billText, source_type: "text" }),
      });
      const json = await res.json();
      if (json.saved_count > 0) {
        showToast("success", t("subscriptions.aiFound", { count: json.saved_count }));
        setBillText("");
        setShowImport(false);
        fetchSubs();
      } else {
        showToast("info", t("subscriptions.aiNotFound"));
      }
    } catch {
      showToast("error", t("subscriptions.parseFailed"));
    } finally {
      setParsing(false);
    }
  };

  const handleCancel = async (id: string, name: string) => {
    if (!confirm(t("subscriptions.confirmCancel", { name }))) return;
    try {
      await subscriptions.cancel(id);
      showToast("success", t("subscriptions.cancelled", { name }));
      fetchSubs();
    } catch {
      showToast("error", t("dashboard.toast.operationFailed"));
    }
  };

  const tabs = [
    { key: "active", label: t("subscriptions.active") },
    { key: "paused", label: t("subscriptions.paused") },
    { key: "cancelled", label: t("subscriptions.cancelledTab") },
  ];

  const emptyMessages: Record<string, string> = {
    active: t("subscriptions.emptyActive"),
    paused: t("subscriptions.emptyPaused"),
    cancelled: t("subscriptions.emptyCancelled"),
  };

  return (
    <div>
      <div className="flex justify-between items-center mb-4">
        <div className="flex gap-2">
          {tabs.map(tab => (
            <button
              key={tab.key}
              onClick={() => setFilter(tab.key)}
              className={`px-3 py-1.5 rounded-lg text-sm transition-colors ${
                filter === tab.key ? "bg-indigo-600 text-white" : "bg-white text-gray-600 border border-gray-200 hover:bg-gray-50"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
        <button
          onClick={() => setShowImport(!showImport)}
          className="px-3 py-1.5 text-sm border border-dashed border-indigo-300 text-indigo-600 rounded-lg hover:bg-indigo-50 transition-colors"
        >
          {showImport ? t("subscriptions.collapse") : t("subscriptions.pasteBill")}
        </button>
      </div>

      {showImport && (
        <div className="bg-white rounded-xl border border-gray-200 p-4 mb-4">
          <p className="text-sm font-medium text-gray-700 mb-2">{t("subscriptions.pasteTitle")}</p>
          <textarea
            value={billText}
            onChange={e => setBillText(e.target.value)}
            rows={5}
            placeholder={t("subscriptions.pastePlaceholder")}
            className="w-full border border-gray-200 rounded-lg p-3 text-sm resize-none focus:outline-none focus:border-indigo-400"
          />
          <div className="flex justify-between items-center mt-2">
            <p className="text-xs text-gray-400">{t("subscriptions.aiHint")}</p>
            <button
              onClick={handleParseText}
              disabled={parsing || billText.trim().length < 10}
              className="px-4 py-1.5 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {parsing ? t("subscriptions.parsing") : t("subscriptions.aiDetect")}
            </button>
          </div>
        </div>
      )}

      <div className="space-y-2">
        {subs.map((sub: any) => (
          <div key={sub.id} className="bg-white rounded-lg border border-gray-200 flex items-center justify-between hover:shadow-sm transition-shadow">
            <Link
              to={`/subscriptions/${sub.id}`}
              className="flex-1 p-4"
            >
              <div>
                <div className="font-medium text-sm">{sub.merchant_name}</div>
                <div className="text-xs text-gray-500 mt-0.5">
                  {sub.payment_method ? `${sub.payment_method} · ` : ""}
                  {cycleLabel[sub.billing_cycle as string] || sub.billing_cycle}
                </div>
              </div>
              <div className="text-right">
                <div className="text-sm font-medium">{sub.amount != null ? format(sub.amount) : ""}</div>
                {sub.next_billing_date && (
                  <div className="text-xs text-gray-400">{t("subscriptions.nextBilling")}: {sub.next_billing_date}</div>
                )}
                {sub.confidence < 0.7 && (
                  <div className="text-xs text-amber-500">{t("subscriptions.confidence")}: {(sub.confidence * 100).toFixed(0)}%</div>
                )}
              </div>
            </Link>
            {filter === "active" && (
              <button
                onClick={() => handleCancel(sub.id, sub.merchant_name)}
                className="mr-3 px-3 py-1 text-xs text-red-500 hover:bg-red-50 rounded-md transition-colors"
              >
                {t("common.cancel")}
              </button>
            )}
          </div>
        ))}
        {subs.length === 0 && (
          <div className="text-center py-16">
            <div className="text-5xl mb-3">📋</div>
            <p className="text-gray-500 mb-1">{emptyMessages[filter]}</p>
            <p className="text-sm text-gray-400 mb-4">
              {filter === "active" ? t("subscriptions.emptyActiveHint") : ""}
            </p>
            {filter === "active" && (
              <button
                onClick={() => setShowImport(true)}
                className="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors"
              >
                {t("subscriptions.startImport")}
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
