"use client";

import { useTranslations } from "next-intl";
import { appIcons } from "@/components/ui/icons";
import { cx } from "@/lib/cx";
import type { StoredTheme } from "./public-theme.helpers";
import { usePublicTheme } from "./use-public-theme";

// The public pages' light / dark switch, kept in this browser.
export function ThemeToggle() {
  const { theme, toggle } = usePublicTheme();
  return <ThemeToggleButton theme={theme} onToggle={toggle} />;
}

type ThemeToggleButtonProps = {
  /** The theme in effect; null until the page knows it. */
  theme: StoredTheme | null;
  onToggle: () => void;
  isDisabled?: boolean;
};

// The light / dark button, for the public pages and the dashboard's header
// (plan, v194). It shows the theme to switch to, and draws no icon until the
// page knows the one in effect.
export function ThemeToggleButton({ theme, onToggle, isDisabled = false }: ThemeToggleButtonProps) {
  const t = useTranslations("themeToggle");
  const label = theme === null ? t("label") : t(theme === "dark" ? "toLight" : "toDark");
  const Icon = theme === "dark" ? appIcons.lightMode : appIcons.darkMode;

  return (
    <button
      type="button"
      onClick={onToggle}
      disabled={isDisabled}
      aria-label={label}
      title={label}
      className="inline-grid size-10 shrink-0 cursor-pointer place-items-center rounded-full bg-control text-fg transition-colors duration-120 ease-out hover:bg-inset disabled:cursor-default"
    >
      <Icon size={18} aria-hidden className={cx(theme === null && "invisible")} />
    </button>
  );
}
