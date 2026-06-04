import { useTranslation } from "react-i18next";

export default function TermsOfService() {
  const { t } = useTranslation();

  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-2">{t("legal.termsTitle")}</h2>
      <p className="text-sm text-gray-400 mb-6">{t("legal.lastUpdated", { date: "2026-06-04" })}</p>

      <Section title={t("legal.sections.serviceDesc.title")}>
        <p className="text-sm text-gray-600">{t("legal.sections.serviceDesc.content")}</p>
      </Section>

      <Section title={t("legal.sections.userResp.title")}>
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>{t("legal.sections.userResp.accuracy")}</li>
          <li>{t("legal.sections.userResp.activity")}</li>
          <li>{t("legal.sections.userResp.illegal")}</li>
          <li>{t("legal.sections.userResp.tamper")}</li>
        </ul>
      </Section>

      <Section title={t("legal.sections.availability.title")}>
        <p className="text-sm text-gray-600">{t("legal.sections.availability.content")}</p>
      </Section>

      <Section title={t("legal.sections.ip.title")}>
        <p className="text-sm text-gray-600">{t("legal.sections.ip.content")}</p>
      </Section>

      <Section title={t("legal.sections.disclaimer.title")}>
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>{t("legal.sections.disclaimer.aiAdvice")}</li>
          <li>{t("legal.sections.disclaimer.accuracy")}</li>
          <li>{t("legal.sections.disclaimer.rate")}</li>
        </ul>
      </Section>

      <Section title={t("legal.sections.changes.title")}>
        <p className="text-sm text-gray-600">{t("legal.sections.changes.content")}</p>
      </Section>

      <Section title={t("legal.sections.law.title")}>
        <p className="text-sm text-gray-600">{t("legal.sections.law.content")}</p>
      </Section>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="mb-6">
      <h3 className="text-base font-semibold text-gray-700 mb-2">{title}</h3>
      {children}
    </div>
  );
}
