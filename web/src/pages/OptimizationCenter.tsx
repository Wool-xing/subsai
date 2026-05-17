import { useEffect, useState } from "react";
import { optimization } from "../api";
import { showToast } from "../components/Toast";

interface Suggestion {
  id: string;
  title: string;
  description: string;
  potential_savings: number;
  suggestion_type: string;
  subscription_id: string;
}

export default function OptimizationCenter() {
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
      showToast("success", "AI分析完成");
      fetchData();
    } catch {
      showToast("error", "AI分析失败，请确认已配置DASHSCOPE_API_KEY");
    } finally {
      setAnalyzing(false);
    }
  };

  const dismiss = async (id: string) => {
    try {
      await optimization.dismiss(id);
      showToast("info", "已忽略");
      fetchData();
    } catch {
      showToast("error", "操作失败");
    }
  };

  const apply = async (id: string) => {
    try {
      const res = await fetch(`/api/optimization/${id}/apply`, {
        method: "PUT",
        headers: { Authorization: `Bearer ${localStorage.getItem("access_token")}`, "Content-Type": "application/json" },
      });
      const json = await res.json();
      showToast("success", json.message || "已采纳建议");
      fetchData();
    } catch {
      showToast("error", "操作失败");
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
          <h2 className="text-2xl font-bold text-gray-800">优化中心</h2>
          <p className="text-sm text-gray-400 mt-0.5">AI分析订阅，发现省钱空间</p>
        </div>
        <button
          onClick={runOptimization}
          disabled={analyzing}
          className="px-4 py-2 bg-violet-600 text-white text-sm rounded-lg hover:bg-violet-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {analyzing ? "分析中..." : "重新分析"}
        </button>
      </div>

      {suggestions.length === 0 ? (
        <div className="text-center py-16">
          <div className="text-5xl mb-3">💡</div>
          <p className="text-gray-500 mb-1">暂无优化建议</p>
          <p className="text-sm text-gray-400 mb-4">点击上方"重新分析"，AI将扫描你的订阅寻找优化空间</p>
          <button
            onClick={runOptimization}
            disabled={analyzing}
            className="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors"
          >
            开始分析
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
                    可节省 ¥{s.potential_savings}/年
                  </p>
                ) : null}
              </div>
              <div className="flex gap-2 ml-4 shrink-0">
                <button
                  onClick={() => apply(s.id)}
                  className="px-3 py-1.5 text-sm bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                >
                  采纳
                </button>
                <button
                  onClick={() => dismiss(s.id)}
                  className="px-3 py-1.5 text-sm text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  忽略
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
