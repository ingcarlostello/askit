import { ArrowUpRight } from "lucide-react";
import { useTranslations } from "next-intl";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { SIC_URL } from "@/features/legal/legal.constants";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { CONTACT_EMAIL, LEGAL_PATHS } from "@/lib/site.constants";
import { SECTION_IDS } from "../landing.constants";

const pill =
  "inline-flex h-9 items-center rounded-full bg-card px-3.5 text-label transition-colors duration-120 hover:bg-inset";

// Home page sections as links (not bare #anchors), so they also work from
// the legal pages, which share this footer.
function homeSection(id: string) {
  return { pathname: "/", hash: id };
}

export function LandingFooter() {
  const t = useTranslations("landing.footer");

  return (
    <footer className="pb-10">
      <div className="flex flex-wrap items-center justify-between gap-4 border-t border-separator pt-7">
        <Link href={homeSection(SECTION_IDS.top)} className="rounded-md">
          <AskitLogo title="askit" className="h-7" />
        </Link>
        <nav aria-label={t("navLabel")} className="flex flex-wrap gap-1.5">
          <Link href={homeSection(SECTION_IDS.features)} className={pill}>
            {t("features")}
          </Link>
          <Link href={homeSection(SECTION_IDS.pricing)} className={pill}>
            {t("pricing")}
          </Link>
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
          <Link href={LEGAL_PATHS.agreement} className={pill} prefetch={false}>
            {t("agreement")}
          </Link>
          <a href={SIC_URL} aria-label={t("sicLabel")} className={cx(pill, "gap-1")}>
            SIC
            <ArrowUpRight size={14} aria-hidden />
          </a>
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
