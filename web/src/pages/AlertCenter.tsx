import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { alerts } from "../api";

export default function AlertCenter() {
  const { t } = useTranslation();
  const [items, setItems] = useState<any[]>([]);

  const typeLabels: Record<string, string> = {
    trial_ending: t("alertCenter.trialEnding"),
    price_increase: t("alertCenter.priceIncrease"),
    unused: t("alertCenter.likelyUnused"),
    anomaly: t("alertCenter.anomalyCharge"),
  };

  useEffect(() => {
    alerts.list().then((res: any) => setItems(res.items || []));
  }, []);

  return (
    <div>
      <h2 className="text-lg font-semibold mb-4">{t("alertCenter.title")}</h2>
      <div className="space-y-2">
        {items.map((a: any) => (
          <div key={a.id} className={`bg-white rounded-lg p-4 border ${a.is_read ? "border-gray-100 opacity-60" : "border-gray-200"}`}>
            <div className="flex items-start justify-between">
              <div>
                <span className="text-xs px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">
                  {typeLabels[a.alert_type] || a.alert_type}
                </span>
                <div className="font-medium text-sm mt-1">{a.title}</div>
                <div className="text-xs text-gray-500 mt-0.5">{a.body}</div>
              </div>
              {!a.is_read && (
                <button
                  onClick={() => alerts.markRead(a.id).then(() => setItems(prev => prev.map(x => x.id === a.id ? { ...x, is_read: true } : x)))}
                  className="text-xs text-indigo-600 shrink-0"
                >
                  {t("alertCenter.markRead")}
                </button>
              )}
            </div>
          </div>
        ))}
        {items.length === 0 && <div className="text-center text-gray-400 py-12">{t("alertCenter.noAlerts")}</div>}
      </div>
    </div>
  );
}
