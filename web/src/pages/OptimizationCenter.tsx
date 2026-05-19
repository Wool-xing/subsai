import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { optimization } from "../api";
import { showToast } from "../components/Toast";
import { useCurrency } from "../hooks/useCurrency";

interface Suggestion {
  id: string;
  title: string;
  description: string;
  potential_savings: number;
  suggestion_type: string;
  subscription_id: string;
}

export default function OptimizationCenter() {
  const { t } = useTranslation();
  const { format } = useCurrency();
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);

  const fetchData = () => {
    setLoading(true);
    fetch("/api/optimization/", {
      headers: { Authorization: `Bearer ${localStorage.getItem("access_token")}` },
    })
      .then(r => r.json())
      .then(data => setSuggestions(data.suggestions || []))
      .finally(() => setLoading(false));
  };

  useEffect(() => { fetchData(); }, []);

  const runOptimization = async () => {
    setAnalyzing(true);
    try {
      await optimization.run();
      showToast("success", t("optimization.analysisDone"));
      fetchData();
    } catch {
      showToast("error", t("dashboard.toast.optimizationFailed"));
    } finally {
      setAnalyzing(false);
    }
  };

  const dismiss = async (id: string) => {
    try {
      await optimization.dismiss(id);
      showToast("info", t("optimization.dismissed"));
      fetchData();
    } catch {
      showToast("error", t("dashboard.toast.operationFailed"));
    }
  };

  const apply = async (id: string) => {
    try {
      const res = await fetch(`/api/optimization/${id}/apply`, {
        method: "PUT",
        headers: { Authorization: `Bearer ${localStorage.getItem("access_token")}`, "Content-Type": "application/json" },
      });
      const json = await res.json();
      showToast("success", json.message || t("optimization.applied"));
      fetchData();
    } catch {
      showToast("error", t("dashboard.toast.operationFailed"));
    }
  };

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" />
    </div>
  );

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">{t("optimization.title")}</h2>
          <p className="text-sm text-gray-400 mt-0.5">{t("optimization.subtitle")}</p>
        </div>
        <button
          onClick={runOptimization}
          disabled={analyzing}
          className="px-4 py-2 bg-violet-600 text-white text-sm rounded-lg hover:bg-violet-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {analyzing ? t("optimization.analyzing") : t("optimization.reanalyze")}
        </button>
      </div>

      {suggestions.length === 0 ? (
        <div className="text-center py-16">
          <div className="text-5xl mb-3">💡</div>
          <p className="text-gray-500 mb-1">{t("optimization.empty")}</p>
          <p className="text-sm text-gray-400 mb-4">{t("optimization.emptyHint")}</p>
          <button
            onClick={runOptimization}
            disabled={analyzing}
            className="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors"
          >
            {t("optimization.startAnalysis")}
          </button>
        </div>
      ) : (
        <div className="space-y-3">
          {suggestions.map((s) => (
            <div key={s.id} className="bg-white rounded-xl border border-gray-100 p-5 flex justify-between items-start">
              <div className="flex-1">
                <h3 className="font-medium text-gray-800">{s.title}</h3>
                <p className="text-sm text-gray-500 mt-1">{s.description}</p>
                {s.potential_savings > 0 ? (
                  <p className="text-sm text-green-600 font-medium mt-2">
                    {t("optimization.savings", { amount: format(s.potential_savings) })}
                  </p>
                ) : null}
              </div>
              <div className="flex gap-2 ml-4 shrink-0">
                <button
                  onClick={() => apply(s.id)}
                  className="px-3 py-1.5 text-sm bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                >
                  {t("dashboard.apply")}
                </button>
                <button
                  onClick={() => dismiss(s.id)}
                  className="px-3 py-1.5 text-sm text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  {t("dashboard.dismiss")}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
