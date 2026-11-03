"use client";

import { useLocale, useTranslations } from "next-intl";
import { Link, usePathname } from "@/i18n/navigation";
import { routing } from "@/i18n/routing";

export function LocaleSwitcher() {
  const t = useTranslations("LocaleSwitcher");
  const current = useLocale();
  const pathname = usePathname();

  return (
    <nav
      aria-label={t("label")}
      className="inline-flex gap-1 rounded-full bg-control p-1"
    >
      {routing.locales.map((locale) => (
        <Link
          key={locale}
          href={pathname}
          locale={locale}
          aria-current={locale === current ? "true" : undefined}
          className="grid h-10 min-w-12 place-items-center rounded-full px-3 text-label text-fg-muted transition-colors duration-120 hover:text-fg aria-[current]:bg-inverse aria-[current]:text-on-inverse"
        >
          {t(locale)}
        </Link>
      ))}
    </nav>
  );
}
