import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { clearToken, bills } from "../api";

interface Connection {
  id: string;
  source_type: string;
  status: string;
  last_synced_at: string | null;
}

export default function Settings() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const [connections, setConnections] = useState<Connection[]>([]);
  const [importing, setImporting] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [sourceType, setSourceType] = useState("alipay");

  const sourceLabel: Record<string, string> = {
    alipay: t("settings.sources.alipay"),
    wechat: t("settings.sources.wechat"),
    bank: t("settings.sources.bank"),
    manual: t("settings.sources.manual"),
  };
  const sourceColor: Record<string, string> = {
    alipay: "bg-blue-100 text-blue-700",
    wechat: "bg-green-100 text-green-700",
    bank: "bg-purple-100 text-purple-700",
    manual: "bg-gray-100 text-gray-600",
  };

  const loadConnections = () => {
    bills.connections().then(setConnections).catch(() => {});
  };

  useEffect(loadConnections, []);

  const handleImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setImporting(true);
    setResult(null);
    try {
      const res = await bills.import(sourceType, file);
      setResult(res);
      loadConnections();
    } catch (err: any) {
      setResult({ error: err.message });
    } finally {
      setImporting(false);
    }
  };

  const logout = () => {
    clearToken();
    navigate("/login");
  };

  const dateLocale = i18n.language === "zh-CN" ? "zh-CN" : "en-US";

  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-800 mb-6">{t("settings.title")}</h2>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="text-sm font-medium text-gray-700 mb-3">{t("settings.billImport")}</h3>
        <div className="flex gap-2 mb-3">
          {(["alipay", "wechat", "bank"] as const).map((type) => (
            <button
              key={type}
              onClick={() => setSourceType(type)}
              className={`px-3 py-1.5 rounded-lg text-sm transition-colors ${
                sourceType === type ? "bg-indigo-600 text-white" : "bg-gray-100 text-gray-600"
              }`}
            >
              {sourceLabel[type]}
            </button>
          ))}
        </div>
        <label className="inline-block bg-indigo-50 text-indigo-700 px-4 py-2 rounded-lg text-sm cursor-pointer hover:bg-indigo-100 transition-colors">
          {importing ? t("settings.importing") : t("settings.selectCsv")}
          <input type="file" accept=".csv" onChange={handleImport} className="hidden" />
        </label>

        {result && !result.error && (
          <div className="mt-3 p-3 bg-green-50 rounded-lg text-sm text-green-700">
            {t("settings.importResult", {
              transactions: result.imported_transactions,
              detected: result.detected_subscriptions,
              saved: result.saved_subscriptions,
            })}
          </div>
        )}
        {result?.error && (
          <div className="mt-3 p-3 bg-red-50 rounded-lg text-sm text-red-600">{result.error}</div>
        )}
      </div>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="text-sm font-medium text-gray-700 mb-3">{t("settings.connectedSources")}</h3>
        {connections.length === 0 ? (
          <p className="text-sm text-gray-400">{t("settings.noConnections")}</p>
        ) : (
          <div className="space-y-2">
            {connections.map((c) => (
              <div key={c.id} className="flex justify-between items-center py-1">
                <span className={`text-xs px-2 py-0.5 rounded-full ${sourceColor[c.source_type] || ""}`}>
                  {sourceLabel[c.source_type] || c.source_type}
                </span>
                <span className="text-xs text-gray-400">
                  {c.last_synced_at
                    ? t("settings.lastSync", { date: new Date(c.last_synced_at).toLocaleDateString(dateLocale) })
                    : t("settings.notSynced")}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="text-sm font-medium text-gray-700 mb-3">{t("settings.notifications")}</h3>
        <div className="space-y-3 text-sm">
          {[
            { label: t("settings.notifItems.trialExpiry"), desc: t("settings.notifItems.trialExpiryDesc") },
            { label: t("settings.notifItems.priceChange"), desc: t("settings.notifItems.priceChangeDesc") },
            { label: t("settings.notifItems.anomalyCharge"), desc: t("settings.notifItems.anomalyChargeDesc") },
            { label: t("settings.notifItems.monthlyReport"), desc: t("settings.notifItems.monthlyReportDesc") },
          ].map((item) => (
            <label key={item.label} className="flex items-center gap-3">
              <input type="checkbox" defaultChecked className="accent-indigo-600" />
              <div>
                <div>{item.label}</div>
                <div className="text-xs text-gray-400">{item.desc}</div>
              </div>
            </label>
          ))}
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="text-sm font-medium text-gray-700 mb-2">{t("settings.about")}</h3>
        <p className="text-sm text-gray-800">SubsAI v1.0.0</p>
        <p className="text-xs text-gray-400 mt-1">{t("settings.aboutDesc")}</p>
        <div className="flex gap-4 mt-3 pt-3 border-t border-gray-100">
          <a href="/privacy" className="text-xs text-indigo-600 hover:underline">{t("legal.privacyTitle")}</a>
          <a href="/terms" className="text-xs text-indigo-600 hover:underline">{t("legal.termsTitle")}</a>
        </div>
      </div>

      <button
        onClick={logout}
        className="w-full py-2.5 text-sm text-red-600 bg-red-50 rounded-lg hover:bg-red-100 transition-colors"
      >
        {t("settings.logout")}
      </button>
    </div>
  );
}
