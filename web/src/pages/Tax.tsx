import { useEffect, useState } from "react"; import { useTranslation } from "react-i18next"; import { tax } from "../api"; import { useCurrency } from "../hooks/useCurrency";

// China progressive tax brackets (simplified for display)
const TAX_BRACKETS = [
  { max: 36000, rate: 3, label: "3%" },
  { max: 144000, rate: 10, label: "10%" },
  { max: 300000, rate: 20, label: "20%" },
  { max: 420000, rate: 25, label: "25%" },
  { max: 660000, rate: 30, label: "30%" },
  { max: 960000, rate: 35, label: "35%" },
  { max: Infinity, rate: 45, label: "45%" },
];

function TaxBracketBar({ taxableIncome }: { taxableIncome: number }) {
  const maxBracket = TAX_BRACKETS[TAX_BRACKETS.length - 1].max;
  const displayMax = Math.min(500000, Math.max(taxableIncome * 1.3, 200000));

  return (
    <div className="mt-3">
      <p className="text-xs text-gray-500 mb-2">税率区间</p>
      <div className="flex h-4 rounded-full overflow-hidden bg-gray-100">
        {TAX_BRACKETS.map((b, i) => {
          const width = Math.min(b.max, displayMax) / displayMax * 100 -
            (i > 0 ? Math.min(TAX_BRACKETS[i - 1].max, displayMax) / displayMax * 100 : 0);
          if (width <= 0) return null;
          const isActive = taxableIncome > (i > 0 ? TAX_BRACKETS[i - 1].max : 0);
          const colors = ["bg-green-300", "bg-lime-400", "bg-yellow-400", "bg-amber-500", "bg-orange-500", "bg-red-500", "bg-rose-600"];
          return (
            <div
              key={i}
              className={`h-full flex items-center justify-center text-[9px] text-white font-medium ${colors[i]} ${isActive ? "" : "opacity-30"}`}
              style={{ width: `${Math.max(width, 5)}%` }}
            >
              {b.label}
            </div>
          );
        })}
      </div>
      <div className="relative h-4 mt-0.5">
        <div
          className="absolute top-0 w-0.5 h-4 bg-gray-800 rounded"
          style={{ left: `${Math.min((taxableIncome / displayMax) * 100, 98)}%` }}
        >
          <span className="absolute -top-5 left-1/2 -translate-x-1/2 text-[10px] text-gray-600 whitespace-nowrap">
            ¥{taxableIncome.toLocaleString()}
          </span>
        </div>
      </div>
    </div>
  );
}

function QuarterlyBar({ quarters }: { quarters: Record<string, number> }) {
  const maxQ = Math.max(...Object.values(quarters), 1);
  const qNames: Record<string, string> = { Q1: "Q1", Q2: "Q2", Q3: "Q3", Q4: "Q4" };

  return (
    <div className="mt-2">
      <div className="flex items-end gap-2 h-20">
        {Object.entries(quarters).map(([q, amount]) => (
          <div key={q} className="flex-1 flex flex-col items-center">
            <span className="text-[10px] text-gray-500 mb-1">¥{(amount / 1000).toFixed(0)}k</span>
            <div
              className="w-full bg-indigo-500 rounded-t"
              style={{ height: `${(amount / maxQ) * 100}%`, minHeight: 4 }}
            />
          </div>
        ))}
      </div>
      <div className="flex gap-2 mt-1">
        {Object.keys(quarters).map((q) => (
          <span key={q} className="flex-1 text-center text-[10px] text-gray-400">{qNames[q] || q}</span>
        ))}
      </div>
    </div>
  );
}

export default function TaxPage() {
  const { t } = useTranslation();
  const { format } = useCurrency();
  const [data, setData] = useState<any>(null);
  useEffect(() => { tax.summary().then(setData).catch(() => {}); }, []);
  if (!data) return <div className="text-center py-12 text-gray-400">{t("common.loading")}</div>;

  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-800 mb-6">{t("tax.title")}</h2>

      {/* Top stats */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-white rounded-xl border border-gray-100 p-5">
          <p className="text-sm text-gray-400">{t("tax.yearlyIncome")}</p>
          <p className="text-3xl font-bold text-gray-800">{data.current_year_income != null ? format(data.current_year_income) : "—"}</p>
        </div>
        <div className="bg-white rounded-xl border border-gray-100 p-5">
          <p className="text-sm text-gray-400">{t("tax.estimatedTax")}</p>
          <p className="text-3xl font-bold text-amber-600">{data.estimated_tax != null ? format(data.estimated_tax) : "—"}</p>
          <p className="text-xs text-gray-400 mt-1">起征点 ¥{format(data.threshold_used || 60000)}</p>
        </div>
        <div className="bg-white rounded-xl border border-gray-100 p-5">
          <p className="text-sm text-gray-400">实际税率</p>
          <p className="text-3xl font-bold text-indigo-600">{data.effective_rate != null ? `${data.effective_rate}%` : "—"}</p>
          <p className="text-xs text-gray-400 mt-1">适用 {data.tax_bracket || "—"} 档</p>
        </div>
      </div>

      {/* Tax bracket bar */}
      {data.taxable_income > 0 && (
        <div className="bg-white rounded-xl border border-gray-100 p-5 mb-6">
          <h3 className="font-medium text-gray-800 mb-1">税率区间</h3>
          <p className="text-xs text-gray-500 mb-2">
            应纳税所得额 ¥{format(data.taxable_income)}
            {data.deductions > 0 && <> · 专项扣除 ¥{format(data.deductions)}</>}
          </p>
          <TaxBracketBar taxableIncome={data.taxable_income} />
        </div>
      )}

      {/* Quarterly breakdown */}
      {data.quarterly_income && Object.keys(data.quarterly_income).length > 0 && (
        <div className="bg-white rounded-xl border border-gray-100 p-5 mb-6">
          <h3 className="font-medium text-gray-800 mb-1">季度收入分布</h3>
          <p className="text-xs text-gray-400 mb-2">按季度预估收入，便于分期预缴</p>
          <QuarterlyBar quarters={data.quarterly_income} />
        </div>
      )}

      {/* AI tax tips */}
      {data.ai_tips?.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-100 p-4">
          <h3 className="font-medium text-gray-800 mb-3">💡 {t("tax.aiTaxTips")}</h3>
          {data.ai_tips.map((tip: string, i: number) => (
            <p key={i} className="text-sm text-gray-600 bg-blue-50 rounded px-3 py-2 mb-2">{tip}</p>
          ))}
        </div>
      )}
    </div>
  );
}
