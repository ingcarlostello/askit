import { useTranslations } from "next-intl";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { Link } from "@/i18n/navigation";
import { CONTACT_EMAIL, LEGAL_PATHS } from "@/lib/site.constants";
import { SECTION_IDS } from "../landing.constants";

const pill =
  "inline-flex h-9 items-center rounded-full bg-card px-3.5 text-label transition-colors duration-120 hover:bg-inset";

export function LandingFooter() {
  const t = useTranslations("landing.footer");

  return (
    <footer className="pb-10">
      <div className="flex flex-wrap items-center justify-between gap-4 border-t border-separator pt-7">
        <a href={`#${SECTION_IDS.top}`} className="rounded-md">
          <AskitLogo title="askit" className="h-7" />
        </a>
        <nav aria-label={t("navLabel")} className="flex flex-wrap gap-1.5">
          <a href={`#${SECTION_IDS.features}`} className={pill}>
            {t("features")}
          </a>
          <a href={`#${SECTION_IDS.pricing}`} className={pill}>
            {t("pricing")}
          </a>
          <Link href={LEGAL_PATHS.terms} className={pill} prefetch={false}>
            {t("terms")}
          </Link>
          <Link href={LEGAL_PATHS.privacy} className={pill} prefetch={false}>
            {t("privacy")}
          </Link>
          <Link href={LEGAL_PATHS.dataPolicy} className={pill} prefetch={false}>
            {t("dataPolicy")}
          </Link>
          <Link href={LEGAL_PATHS.refunds} className={pill} prefetch={false}>
            {t("refunds")}
          </Link>
        </nav>
        <div className="flex flex-col gap-0.5 text-label text-fg-muted">
          <span>
            {t("contact")} <span className="text-fg select-all">{CONTACT_EMAIL}</span>
          </span>
          <span>{t("copyright", { year: "2026" })}</span>
        </div>
      </div>
    </footer>
  );
}
