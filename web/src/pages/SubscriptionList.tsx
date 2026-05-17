import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { subscriptions } from "../api";
import { showToast } from "../components/Toast";

const cycleLabel: Record<string, string> = { monthly: "月付", yearly: "年付", weekly: "周付", quarterly: "季付" };

export default function SubscriptionList() {
  const [subs, setSubs] = useState<any[]>([]);
  const [filter, setFilter] = useState("active");
  const [showImport, setShowImport] = useState(false);
  const [billText, setBillText] = useState("");
  const [parsing, setParsing] = useState(false);

  const fetchSubs = () => {
    subscriptions.list(filter).then(setSubs);
  };

  useEffect(() => { fetchSubs(); }, [filter]);

  const handleParseText = async () => {
    if (billText.trim().length < 10) {
      showToast("error", "请粘贴至少10个字符的账单内容");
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
        showToast("success", `AI识别到 ${json.saved_count} 个订阅`);
        setBillText("");
        setShowImport(false);
        fetchSubs();
      } else {
        showToast("info", "未识别到订阅信息，请检查内容格式");
      }
    } catch {
      showToast("error", "解析失败，请确认已配置DASHSCOPE_API_KEY");
    } finally {
      setParsing(false);
    }
  };

  const handleCancel = async (id: string, name: string) => {
    if (!confirm(`确定取消订阅 ${name}？`)) return;
    try {
      await subscriptions.cancel(id);
      showToast("success", `已取消 ${name}`);
      fetchSubs();
    } catch {
      showToast("error", "操作失败");
    }
  };

  const tabs = [
    { key: "active", label: "活跃" },
    { key: "paused", label: "暂停" },
    { key: "cancelled", label: "已取消" },
  ];

  return (
    <div>
      <div className="flex justify-between items-center mb-4">
        <div className="flex gap-2">
          {tabs.map(t => (
            <button
              key={t.key}
              onClick={() => setFilter(t.key)}
              className={`px-3 py-1.5 rounded-lg text-sm transition-colors ${
                filter === t.key ? "bg-indigo-600 text-white" : "bg-white text-gray-600 border border-gray-200 hover:bg-gray-50"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
        <button
          onClick={() => setShowImport(!showImport)}
          className="px-3 py-1.5 text-sm border border-dashed border-indigo-300 text-indigo-600 rounded-lg hover:bg-indigo-50 transition-colors"
        >
          {showImport ? "收起" : "+ 粘贴账单"}
        </button>
      </div>

      {showImport && (
        <div className="bg-white rounded-xl border border-gray-200 p-4 mb-4">
          <p className="text-sm font-medium text-gray-700 mb-2">粘贴账单文本（邮件/短信/银行通知）</p>
          <textarea
            value={billText}
            onChange={e => setBillText(e.target.value)}
            rows={5}
            placeholder={"示例：\n您的 Netflix 订阅将于 2025-06-15 续费，金额 ¥15.99。\nSpotify Premium 月度订阅 ¥9.99，下次扣款日期 2025-06-20。"}
            className="w-full border border-gray-200 rounded-lg p-3 text-sm resize-none focus:outline-none focus:border-indigo-400"
          />
          <div className="flex justify-between items-center mt-2">
            <p className="text-xs text-gray-400">AI将自动识别其中的订阅信息</p>
            <button
              onClick={handleParseText}
              disabled={parsing || billText.trim().length < 10}
              className="px-4 py-1.5 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {parsing ? "识别中..." : "AI 识别订阅"}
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
                <div className="text-sm font-medium">¥{sub.amount?.toFixed(2)}</div>
                {sub.next_billing_date && (
                  <div className="text-xs text-gray-400">下次: {sub.next_billing_date}</div>
                )}
                {sub.confidence < 0.7 && (
                  <div className="text-xs text-amber-500">置信度: {(sub.confidence * 100).toFixed(0)}%</div>
                )}
              </div>
            </Link>
            {filter === "active" && (
              <button
                onClick={() => handleCancel(sub.id, sub.merchant_name)}
                className="mr-3 px-3 py-1 text-xs text-red-500 hover:bg-red-50 rounded-md transition-colors"
              >
                取消
              </button>
            )}
          </div>
        ))}
        {subs.length === 0 && (
          <div className="text-center py-16">
            <div className="text-5xl mb-3">📋</div>
            <p className="text-gray-500 mb-1">
              {filter === "active" ? "暂无活跃订阅" : filter === "paused" ? "暂无暂停订阅" : "暂无已取消订阅"}
            </p>
            <p className="text-sm text-gray-400 mb-4">
              {filter === "active" ? "粘贴账单文本或导入CSV文件，AI自动识别订阅" : ""}
            </p>
            {filter === "active" && (
              <button
                onClick={() => setShowImport(true)}
                className="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors"
              >
                粘贴账单开始
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
