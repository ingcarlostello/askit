import { useLocale, useTranslations } from "next-intl";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { LocaleSwitcher } from "@/components/LocaleSwitcher";
import { ThemeToggle } from "@/components/theme/ThemeToggle";
import { buttonStyles } from "@/components/ui/Button";
import { appIcons } from "@/components/ui/icons";
import { SIGN_IN_PATH } from "@/lib/auth/auth.constants";
import { cx } from "@/lib/cx";
import type { EntryMode } from "../landing.helpers";
import { SECTION_IDS } from "../landing.constants";
import { ctaHref } from "../landing.helpers";

const NAV_ITEMS = [
  { key: "home", href: `#${SECTION_IDS.top}` },
  { key: "features", href: `#${SECTION_IDS.features}` },
  { key: "how", href: `#${SECTION_IDS.how}` },
  { key: "pricing", href: `#${SECTION_IDS.pricing}` },
  { key: "faq", href: `#${SECTION_IDS.faq}` },
] as const;

export function LandingHeader({ mode }: { mode: EntryMode }) {
  const t = useTranslations("landing.header");
  const locale = useLocale();

  return (
    <header className="flex flex-wrap items-center justify-between gap-3 py-6 motion-safe:animate-fade">
      <a href={`#${SECTION_IDS.top}`} className="rounded-md">
        <AskitLogo title="askit" className="h-8.5" />
      </a>
      <nav
        aria-label={t("navLabel")}
        className="order-3 w-full rounded-full bg-inset lg:order-none lg:w-auto"
      >
        {/* On a phone the links don't all fit, Spanish above all. The logo already
            goes home, and the fading edge tells there's more to the side; the end
            padding keeps the last link clear of it. Only the links fade, not the bar. */}
        <div className="flex gap-0.5 rounded-full p-1 [scrollbar-width:none] max-sm:overflow-x-auto max-sm:pr-7 max-sm:[mask-image:linear-gradient(to_right,black_92%,transparent)]">
          {NAV_ITEMS.map((item, i) => (
            <a
              key={item.key}
              href={item.href}
              aria-current={i === 0 ? "page" : undefined}
              className={cx(
                "inline-flex h-10 shrink-0 items-center rounded-full px-3 text-body-sm whitespace-nowrap transition-colors duration-120 hover:bg-card/60 aria-[current=page]:bg-card aria-[current=page]:shadow-segment sm:px-4.5",
                item.key === "home" && "max-sm:hidden",
              )}
            >
              {t(`nav.${item.key}`)}
            </a>
          ))}
        </div>
      </nav>
      <div className="flex items-center gap-2">
        <LocaleSwitcher />
        <ThemeToggle />
        {/* A plain link: the landing loads nothing from Clerk. Sign-in offers sign-up.
            On a phone its text doesn't fit beside the logo: an icon, with the text kept for screen readers. */}
        <a
          href={`/${locale}${SIGN_IN_PATH}`}
          title={t("signIn")}
          className={cx(buttonStyles({ variant: "secondary" }), "max-sm:size-10 max-sm:px-0")}
        >
          <appIcons.signIn size={18} aria-hidden className="sm:hidden" />
          <span className="max-sm:sr-only">{t("signIn")}</span>
        </a>
        <span className="hidden sm:block">
          <a href={ctaHref(mode, locale)} className={buttonStyles({ ink: true })}>
            {t(`cta.${mode}`)}
          </a>
        </span>
      </div>
    </header>
  );
}
