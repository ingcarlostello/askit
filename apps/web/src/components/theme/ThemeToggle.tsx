"use client";

import { useTranslations } from "next-intl";
import { appIcons } from "@/components/ui/icons";
import { cx } from "@/lib/cx";
import { usePublicTheme } from "./use-public-theme";

// The public pages' light / dark switch. It shows the theme to switch to, and
// draws no icon until the page knows the one in effect.
export function ThemeToggle() {
  const t = useTranslations("themeToggle");
  const { theme, toggle } = usePublicTheme();
  const label = theme === null ? t("label") : t(theme === "dark" ? "toLight" : "toDark");
  const Icon = theme === "dark" ? appIcons.lightMode : appIcons.darkMode;

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label={label}
      title={label}
      className="inline-grid size-10 shrink-0 cursor-pointer place-items-center rounded-full bg-control text-fg transition-colors duration-120 ease-out hover:bg-inset"
    >
      <Icon size={18} aria-hidden className={cx(theme === null && "invisible")} />
    </button>
  );
}
