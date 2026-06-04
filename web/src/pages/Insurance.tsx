import { useEffect, useState } from "react"; import { useTranslation } from "react-i18next"; import { insurance } from "../api";

export default function InsurancePage() {
  const { t } = useTranslation();
  const [status, setStatus] = useState<any>(null); const [gaps, setGaps] = useState<any[]>([]);
  const load = async () => { const s = await insurance.status(); setStatus(s); try { const d = await insurance.diagnose(); setGaps(d.gaps || []); } catch {} };
  useEffect(() => { load(); }, []);
  const dismiss = async (id: string) => { await insurance.dismissGap(id); load(); };
  return (<div><h2 className="text-2xl font-bold text-gray-800 mb-6">{t("insurance.title")}</h2>{status && <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4"><div className="flex justify-between items-center"><div><p className="text-sm text-gray-400">{t("insurance.healthScore")}</p><p className={"text-4xl font-bold " + (status.health_score > 60 ? "text-green-600" : status.health_score > 30 ? "text-amber-600" : "text-red-500")}>{status.health_score}</p></div><div className="text-right text-xs text-gray-400">{status.summary}</div></div></div>}<div className="space-y-2">{gaps.map((g: any) => (<div key={g.id} className="bg-white rounded-xl border border-gray-100 p-4 flex justify-between items-start"><div><h3 className="font-medium text-gray-800">{g.title}</h3><p className="text-sm text-gray-500">{g.risk}</p><p className="text-xs text-gray-400 mt-1">{g.suggestion}</p></div><button onClick={() => dismiss(g.id)} className="text-xs text-gray-400 hover:text-red-500">{t("insurance.dismiss")}</button></div>))}</div></div>);
}
