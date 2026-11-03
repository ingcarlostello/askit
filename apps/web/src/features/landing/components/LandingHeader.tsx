import { useTranslations } from "next-intl";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { LocaleSwitcher } from "@/components/LocaleSwitcher";
import { buttonStyles } from "@/components/ui/Button";
import type { LandingMode } from "@/lib/env";
import { CTA_HREF, SECTION_IDS } from "../landing.constants";

const NAV_ITEMS = [
  { key: "home", href: `#${SECTION_IDS.top}` },
  { key: "features", href: `#${SECTION_IDS.features}` },
  { key: "how", href: `#${SECTION_IDS.how}` },
  { key: "pricing", href: `#${SECTION_IDS.pricing}` },
  { key: "faq", href: `#${SECTION_IDS.faq}` },
] as const;

export function LandingHeader({ mode }: { mode: LandingMode }) {
  const t = useTranslations("landing.header");

  return (
    <header className="flex flex-wrap items-center justify-between gap-3 py-6 motion-safe:animate-fade">
      <a href={`#${SECTION_IDS.top}`} className="rounded-md">
        <AskitLogo title="askit" className="h-8.5" />
      </a>
      <nav
        aria-label={t("navLabel")}
        className="order-3 flex w-full gap-0.5 overflow-x-auto rounded-full bg-inset p-1 [scrollbar-width:none] lg:order-none lg:w-auto"
      >
        {NAV_ITEMS.map((item, i) => (
          <a
            key={item.key}
            href={item.href}
            aria-current={i === 0 ? "page" : undefined}
            className="inline-flex h-10 shrink-0 items-center rounded-full px-4.5 text-body-sm whitespace-nowrap transition-colors duration-120 hover:bg-card/60 aria-[current=page]:bg-card aria-[current=page]:shadow-segment"
          >
            {t(`nav.${item.key}`)}
          </a>
        ))}
      </nav>
      <div className="flex items-center gap-2">
        <LocaleSwitcher />
        <span className="hidden sm:block">
          <a href={CTA_HREF[mode]} className={buttonStyles({ ink: true })}>
            {t(`cta.${mode}`)}
          </a>
        </span>
      </div>
    </header>
  );
}
