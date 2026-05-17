import { useEffect, useState } from "react";
import { alerts } from "../api";

const typeLabels: Record<string, string> = {
  trial_ending: "试用到期",
  price_increase: "涨价通知",
  unused: "可能未使用",
  anomaly: "异常扣款",
};

export default function AlertCenter() {
  const [items, setItems] = useState<any[]>([]);

  useEffect(() => {
    alerts.list().then(setItems);
  }, []);

  return (
    <div>
      <h2 className="text-lg font-semibold mb-4">提醒中心</h2>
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
                  标记已读
                </button>
              )}
            </div>
          </div>
        ))}
        {items.length === 0 && <div className="text-center text-gray-400 py-12">暂无提醒</div>}
      </div>
    </div>
  );
}
