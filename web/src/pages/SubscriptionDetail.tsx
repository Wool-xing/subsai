import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { subscriptions } from "../api";
import { useCurrency } from "../hooks/useCurrency";

export default function SubscriptionDetail() {
  const { t } = useTranslation();
  const { format } = useCurrency();
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (id) subscriptions.get(id).then(setData);
  }, [id]);

  const cancel = async () => {
    if (!id) return;
    if (!confirm(t("subscriptionDetail.confirmCancel"))) return;
    await subscriptions.cancel(id);
    navigate("/subscriptions");
  };

  if (!data) return null;
  const sub = data.subscription;

  return (
    <div className="max-w-lg">
      <button onClick={() => navigate(-1)} className="text-sm text-gray-500 mb-4">← {t("common.back")}</button>

      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
        <h2 className="text-xl font-bold">{sub.merchant_name}</h2>
        <div className="text-2xl font-bold mt-2">{sub.amount != null ? format(sub.amount) : ""}</div>
        <div className="text-sm text-gray-500">/{(t("cycle." + sub.billing_cycle, sub.billing_cycle) as string)}</div>

        <div className="mt-4 space-y-2 text-sm">
          <div className="flex justify-between"><span className="text-gray-500">{t("subscriptionDetail.nextBilling")}</span><span>{sub.next_billing_date || "—"}</span></div>
          <div className="flex justify-between"><span className="text-gray-500">{t("subscriptionDetail.paymentMethod")}</span><span>{sub.payment_method || "—"}</span></div>
          <div className="flex justify-between"><span className="text-gray-500">{t("subscriptionDetail.aiConfidence")}</span><span>{(sub.confidence * 100).toFixed(0)}%</span></div>
        </div>

        <div className="mt-6 space-y-2">
          <button onClick={cancel} className="w-full bg-red-50 text-red-600 py-2.5 rounded-lg text-sm font-medium hover:bg-red-100 transition-colors">
            {t("subscriptionDetail.cancelSubscription")}
          </button>
        </div>
      </div>

      {data.billing_history?.length > 0 && (
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200 mt-4">
          <h3 className="text-sm font-medium text-gray-500 mb-3">{t("subscriptionDetail.billingHistory")}</h3>
          <div className="space-y-2">
            {data.billing_history.map((h: any) => (
              <div key={h.id} className="flex justify-between text-sm">
                <span className="text-gray-500">{h.billed_at?.slice(0, 10)}</span>
                <span>{h.amount != null ? format(h.amount) : ""}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
