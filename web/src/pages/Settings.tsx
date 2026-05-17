import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { clearToken, bills } from "../api";

interface Connection {
  id: string;
  source_type: string;
  status: string;
  last_synced_at: string | null;
}

const sourceLabel: Record<string, string> = { alipay: "支付宝", wechat: "微信支付", bank: "银行卡", manual: "手动" };
const sourceColor: Record<string, string> = {
  alipay: "bg-blue-100 text-blue-700",
  wechat: "bg-green-100 text-green-700",
  bank: "bg-purple-100 text-purple-700",
  manual: "bg-gray-100 text-gray-600",
};

export default function Settings() {
  const navigate = useNavigate();
  const [connections, setConnections] = useState<Connection[]>([]);
  const [importing, setImporting] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [sourceType, setSourceType] = useState("alipay");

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
      loadConnections(); // refresh connections list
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

  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-800 mb-6">设置</h2>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="text-sm font-medium text-gray-700 mb-3">账单导入</h3>
        <div className="flex gap-2 mb-3">
          {(["alipay", "wechat", "bank"] as const).map((t) => (
            <button
              key={t}
              onClick={() => setSourceType(t)}
              className={`px-3 py-1.5 rounded-lg text-sm transition-colors ${
                sourceType === t ? "bg-indigo-600 text-white" : "bg-gray-100 text-gray-600"
              }`}
            >
              {{ alipay: "支付宝", wechat: "微信支付", bank: "银行卡" }[t]}
            </button>
          ))}
        </div>
        <label className="inline-block bg-indigo-50 text-indigo-700 px-4 py-2 rounded-lg text-sm cursor-pointer hover:bg-indigo-100 transition-colors">
          {importing ? "导入中..." : "选择 CSV 文件"}
          <input type="file" accept=".csv" onChange={handleImport} className="hidden" />
        </label>

        {result && !result.error && (
          <div className="mt-3 p-3 bg-green-50 rounded-lg text-sm text-green-700">
            导入 {result.imported_transactions} 条交易，发现 {result.detected_subscriptions} 个疑似订阅，已保存 {result.saved_subscriptions} 个。
          </div>
        )}
        {result?.error && (
          <div className="mt-3 p-3 bg-red-50 rounded-lg text-sm text-red-600">{result.error}</div>
        )}
      </div>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="text-sm font-medium text-gray-700 mb-3">已连接账单源</h3>
        {connections.length === 0 ? (
          <p className="text-sm text-gray-400">暂无连接。导入账单后自动建立连接。</p>
        ) : (
          <div className="space-y-2">
            {connections.map((c) => (
              <div key={c.id} className="flex justify-between items-center py-1">
                <span className={`text-xs px-2 py-0.5 rounded-full ${sourceColor[c.source_type] || ""}`}>
                  {sourceLabel[c.source_type] || c.source_type}
                </span>
                <span className="text-xs text-gray-400">
                  {c.last_synced_at
                    ? `上次同步: ${new Date(c.last_synced_at).toLocaleDateString("zh-CN")}`
                    : "未同步"}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="text-sm font-medium text-gray-700 mb-3">通知设置</h3>
        <div className="space-y-3 text-sm">
          {[
            { label: "试用到期提醒", desc: "免费试用到期前3天推送" },
            { label: "涨价通知", desc: "订阅价格变化时提醒" },
            { label: "异常扣款", desc: "检测到异常扣款时告警" },
            { label: "月度报告", desc: "每月1日推送上月订阅支出报告" },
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
        <h3 className="text-sm font-medium text-gray-700 mb-2">关于</h3>
        <p className="text-sm text-gray-800">SubsAI v1.0.0</p>
        <p className="text-xs text-gray-400 mt-1">AI订阅管家 — 让你的钱不再被遗忘的订阅偷走</p>
      </div>

      <button
        onClick={logout}
        className="w-full py-2.5 text-sm text-red-600 bg-red-50 rounded-lg hover:bg-red-100 transition-colors"
      >
        退出登录
      </button>
    </div>
  );
}
