"use client";

import { LocaleSwitcherSaving } from "@/components/LocaleSwitcher";
import { ThemeToggleButton } from "@/components/theme/ThemeToggle";
import { usePrefersDark } from "@/components/theme/use-prefers-dark";
import { nextTheme, themeInEffect } from "@/features/account/account.helpers";
import { useDashboardPreferences } from "@/features/account/hooks/use-dashboard-preferences";
import { cx } from "@/lib/cx";

// The dashboard's language and light / dark switchers (plan, v194): in the
// header from tablet up, at the foot of the side menu on a phone. They save
// the account's settings, as Account does, and show at once. "System" is
// picked only in Account: the toggle saves the other one of the theme in
// effect. Nothing while the settings couldn't be read.
export function HeaderPreferences({ className }: { className?: string }) {
  const { preferences, save, isSaving } = useDashboardPreferences();
  const prefersDark = usePrefersDark();
  if (preferences === null) return null;

  // A system theme is unknown until the page hydrates.
  const isKnown = preferences.theme !== "system" || prefersDark !== null;
  const shown = isKnown ? themeInEffect(preferences.theme, prefersDark ?? false) : null;

  return (
    <div className={cx("shrink-0 items-center gap-2", className)}>
      <LocaleSwitcherSaving onSelect={(locale) => save({ locale })} />
      <ThemeToggleButton
        theme={shown}
        isDisabled={isSaving}
        onToggle={() => save({ theme: nextTheme(preferences.theme, prefersDark ?? false) })}
      />
    </div>
  );
}
