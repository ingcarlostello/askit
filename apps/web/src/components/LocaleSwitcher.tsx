"use client";

import { useSearchParams } from "next/navigation";
import { useLocale, useTranslations } from "next-intl";
import type { MouseEvent } from "react";
import { queryInLocale } from "@/i18n/locale-switch.helpers";
import { Link, usePathname, useRouter } from "@/i18n/navigation";
import { routing } from "@/i18n/routing";
import { useLocaleSwitchGuard } from "./LocaleSwitchGuard";

type Locale = (typeof routing.locales)[number];
// What both the links and the router take.
type Href = Parameters<ReturnType<typeof useRouter>["push"]>[0];

// For pages without a query that matters, such as the landing and the legal
// pages: the links carry the path only, so the switcher stays in their
// prerendered HTML.
export function LocaleSwitcher() {
  const pathname = usePathname();
  return <LocaleLinks hrefFor={() => pathname} />;
}

// For pages whose query matters (plan, 7m): sign-in's redirect_url and the
// demo's notice stay, in the new language. A page that would lose something,
// as the demo's chat, can have it ask first (LocaleSwitchGuard). It reads the
// URL, so it goes inside a Suspense boundary.
export function LocaleSwitcherKeepingQuery() {
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const router = useRouter();
  const guard = useLocaleSwitchGuard();

  return (
    <LocaleLinks
      hrefFor={(locale) => ({ pathname, query: queryInLocale(searchParams, locale) })}
      onSwitch={(event, href, locale) => {
        if (!guard.isGuarded || isNewTabClick(event)) return;
        event.preventDefault();
        guard.confirm(() => router.push(href, { locale }));
      }}
    />
  );
}

// For the dashboard (plan, v194), whose language is the account's: a pick is
// saved first (onSelect), and the page moves to it after. A new tab opens the
// other language's address, which the dashboard sends back to the account's.
export function LocaleSwitcherSaving({ onSelect }: { onSelect: (locale: Locale) => void }) {
  const pathname = usePathname();

  return (
    <LocaleLinks
      hrefFor={() => pathname}
      onSwitch={(event, _href, locale) => {
        if (isNewTabClick(event)) return;
        event.preventDefault();
        onSelect(locale);
      }}
    />
  );
}

type LocaleLinksProps = {
  hrefFor: (locale: Locale) => Href;
  onSwitch?: (event: MouseEvent<HTMLAnchorElement>, href: Href, locale: Locale) => void;
};

function LocaleLinks({ hrefFor, onSwitch }: LocaleLinksProps) {
  const t = useTranslations("LocaleSwitcher");
  const current = useLocale();

  return (
    <nav aria-label={t("label")} className="inline-flex gap-1 rounded-full bg-control p-1">
      {routing.locales.map((locale) => {
        const href = hrefFor(locale);
        const isCurrent = locale === current;
        return (
          <Link
            key={locale}
            href={href}
            locale={locale}
            aria-current={isCurrent ? "true" : undefined}
            onClick={isCurrent ? undefined : (event) => onSwitch?.(event, href, locale)}
            className="grid h-10 min-w-12 place-items-center rounded-full px-3 text-label text-fg-muted transition-colors duration-120 hover:text-fg aria-[current]:bg-inverse aria-[current]:text-on-inverse"
          >
            {t(locale)}
          </Link>
        );
      })}
    </nav>
  );
}

// A click that opens the page in a new tab or window leaves this one as it is.
function isNewTabClick(event: MouseEvent) {
  return event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey;
}
