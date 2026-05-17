import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { subscriptions } from "../api";

export default function SubscriptionDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (id) subscriptions.get(id).then(setData);
  }, [id]);

  const cancel = async () => {
    if (!id) return;
    if (!confirm("确认取消此订阅？")) return;
    await subscriptions.cancel(id);
    navigate("/subscriptions");
  };

  if (!data) return null;
  const sub = data.subscription;

  return (
    <div className="max-w-lg">
      <button onClick={() => navigate(-1)} className="text-sm text-gray-500 mb-4">← 返回</button>

      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
        <h2 className="text-xl font-bold">{sub.merchant_name}</h2>
        <div className="text-2xl font-bold mt-2">¥ {sub.amount?.toFixed(2)}</div>
        <div className="text-sm text-gray-500">/{sub.billing_cycle === "monthly" ? "月" : sub.billing_cycle}</div>

        <div className="mt-4 space-y-2 text-sm">
          <div className="flex justify-between"><span className="text-gray-500">下次扣款</span><span>{sub.next_billing_date || "—"}</span></div>
          <div className="flex justify-between"><span className="text-gray-500">支付方式</span><span>{sub.payment_method || "—"}</span></div>
          <div className="flex justify-between"><span className="text-gray-500">AI置信度</span><span>{(sub.confidence * 100).toFixed(0)}%</span></div>
        </div>

        <div className="mt-6 space-y-2">
          <button onClick={cancel} className="w-full bg-red-50 text-red-600 py-2.5 rounded-lg text-sm font-medium hover:bg-red-100 transition-colors">
            取消订阅
          </button>
        </div>
      </div>

      {data.billing_history?.length > 0 && (
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200 mt-4">
          <h3 className="text-sm font-medium text-gray-500 mb-3">过去6个月扣款记录</h3>
          <div className="space-y-2">
            {data.billing_history.map((h: any) => (
              <div key={h.id} className="flex justify-between text-sm">
                <span className="text-gray-500">{h.billed_at?.slice(0, 10)}</span>
                <span>¥{h.amount?.toFixed(2)}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
