import { useTranslation } from "react-i18next";

export default function PrivacyPolicy() {
  const { t } = useTranslation();

  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-2">{t("legal.privacyTitle")}</h2>
      <p className="text-sm text-gray-400 mb-6">{t("legal.lastUpdated", { date: "2026-06-04" })}</p>

      <Section title={t("legal.sections.dataCollection.title")}>
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>{t("legal.sections.dataCollection.account")}</li>
          <li>{t("legal.sections.dataCollection.bills")}</li>
          <li>{t("legal.sections.dataCollection.subscriptions")}</li>
          <li>{t("legal.sections.dataCollection.device")}</li>
        </ul>
      </Section>

      <Section title={t("legal.sections.dataUsage.title")}>
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>{t("legal.sections.dataUsage.identify")}</li>
          <li>{t("legal.sections.dataUsage.analysis")}</li>
          <li>{t("legal.sections.dataUsage.alerts")}</li>
          <li>{t("legal.sections.dataUsage.improve")}</li>
        </ul>
      </Section>

      <Section title={t("legal.sections.dataSecurity.title")}>
        <ul className="list-disc pl-5 space-y-1 text-sm">
          <li>{t("legal.sections.dataSecurity.storage")}</li>
          <li>{t("legal.sections.dataSecurity.encryption")}</li>
          <li>{t("legal.sections.dataSecurity.deletion")}</li>
          <li>{t("legal.sections.dataSecurity.standards")}</li>
        </ul>
      </Section>

      <Section title={t("legal.sections.dataSharing.title")}>
        <p className="text-sm text-gray-600">{t("legal.sections.dataSharing.content")}</p>
      </Section>

      <Section title={t("legal.sections.dataDeletion.title")}>
        <p className="text-sm text-gray-600">{t("legal.sections.dataDeletion.content")}</p>
      </Section>

      <Section title={t("legal.sections.contact.title")}>
        <p className="text-sm text-gray-600">{t("legal.sections.contact.content")}</p>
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
