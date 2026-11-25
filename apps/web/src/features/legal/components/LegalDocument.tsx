import { useFormatter, useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { Link } from "@/i18n/navigation";
import { PRO_PLAN } from "@/lib/plan.constants";
import { CONTACT_EMAIL, LEGAL_PATHS } from "@/lib/site.constants";
import {
  LEGAL_SECTIONS,
  LEGAL_UPDATED_AT,
  OPERATOR,
  POLAR_URL,
  SIC_URL,
  type LegalDocumentId,
} from "../legal.constants";

const LINK = "underline underline-offset-2 transition-colors duration-120 hover:text-fg-muted";

// Tags the legal texts can use in messages/*.json (next-intl rich text).
const TAGS = {
  p: (chunks: ReactNode) => <p>{chunks}</p>,
  ul: (chunks: ReactNode) => (
    <ul className="flex list-disc flex-col gap-2 pl-5 marker:text-fg-muted">{chunks}</ul>
  ),
  li: (chunks: ReactNode) => <li className="pl-1">{chunks}</li>,
  strong: (chunks: ReactNode) => <strong className="font-medium">{chunks}</strong>,
  code: (chunks: ReactNode) => (
    <code className="rounded-sm bg-inset px-1.5 py-0.5 font-mono text-body-sm">{chunks}</code>
  ),
  mail: (chunks: ReactNode) => (
    <a href={`mailto:${CONTACT_EMAIL}`} className={LINK}>
      {chunks}
    </a>
  ),
  terms: (chunks: ReactNode) => (
    <Link href={LEGAL_PATHS.terms} prefetch={false} className={LINK}>
      {chunks}
    </Link>
  ),
  privacy: (chunks: ReactNode) => (
    <Link href={LEGAL_PATHS.privacy} prefetch={false} className={LINK}>
      {chunks}
    </Link>
  ),
  dataPolicy: (chunks: ReactNode) => (
    <Link href={LEGAL_PATHS.dataPolicy} prefetch={false} className={LINK}>
      {chunks}
    </Link>
  ),
  refunds: (chunks: ReactNode) => (
    <Link href={LEGAL_PATHS.refunds} prefetch={false} className={LINK}>
      {chunks}
    </Link>
  ),
  agreement: (chunks: ReactNode) => (
    <Link href={LEGAL_PATHS.agreement} prefetch={false} className={LINK}>
      {chunks}
    </Link>
  ),
  sic: (chunks: ReactNode) => (
    <a href={SIC_URL} className={LINK}>
      {chunks}
    </a>
  ),
  polar: (chunks: ReactNode) => (
    <a href={POLAR_URL} className={LINK}>
      {chunks}
    </a>
  ),
};

// One legal document: title, last-updated date, intro, table of contents and
// sections, all read from legal.<document> in the translation files.
export function LegalDocument({ document }: { document: LegalDocumentId }) {
  const t = useTranslations(`legal.${document}`);
  const tCommon = useTranslations("legal.common");
  const format = useFormatter();
  const sections = LEGAL_SECTIONS[document];

  const updated = format.dateTime(LEGAL_UPDATED_AT[document], {
    dateStyle: "long",
    timeZone: "UTC",
  });
  const values = {
    ...TAGS,
    email: CONTACT_EMAIL,
    nit: OPERATOR.nit,
    phone: OPERATOR.phone,
    address: OPERATOR.address,
    date: updated,
    price: format.number(PRO_PLAN.priceMinor / 100, {
      style: "currency",
      currency: PRO_PLAN.currency,
      currencyDisplay: "code",
    }),
    perDay: PRO_PLAN.demoQuestionsPerDay,
    mb: PRO_PLAN.storageMb,
    questions: format.number(PRO_PLAN.monthlyQuestions, { useGrouping: "always" }),
  };

  return (
    <article
      aria-labelledby="legal-title"
      className="mx-auto flex max-w-180 flex-col gap-10 rounded-2xl bg-card px-5 py-8 sm:px-10 sm:py-12"
    >
      <header className="flex flex-col gap-4 border-b border-separator pb-8">
        <h1 id="legal-title" className="text-title text-balance sm:text-heading">
          {t("title")}
        </h1>
        <p className="text-body-sm text-fg-muted">{tCommon("updated", { date: updated })}</p>
        <div className="flex flex-col gap-3 text-body">{t.rich("intro", values)}</div>
        <p className="rounded-lg bg-inset px-4 py-3 text-body-sm text-fg-muted">
          {tCommon("translationNotice")}
        </p>
      </header>

      <nav aria-labelledby="legal-toc-title" className="flex flex-col gap-2">
        <h2 id="legal-toc-title" className="text-label text-fg-muted">
          {tCommon("onThisPage")}
        </h2>
        <ol className="list-decimal pl-5 text-body-sm marker:text-fg-muted sm:columns-2 sm:gap-x-10">
          {sections.map((key) => (
            <li key={key} className="break-inside-avoid pl-1">
              <a
                href={`#${key}`}
                className="inline-flex min-h-11 items-center underline-offset-2 hover:underline sm:min-h-10"
              >
                {t(`sections.${key}.title`)}
              </a>
            </li>
          ))}
        </ol>
      </nav>

      <div className="flex flex-col gap-9">
        {sections.map((key) => (
          <section key={key} id={key} aria-labelledby={`${key}-title`} className="flex scroll-mt-6 flex-col gap-3">
            <h2 id={`${key}-title`} className="text-card-title">
              {t(`sections.${key}.title`)}
            </h2>
            <div className="flex flex-col gap-3 text-body">{t.rich(`sections.${key}.body`, values)}</div>
          </section>
        ))}
      </div>
    </article>
  );
}
