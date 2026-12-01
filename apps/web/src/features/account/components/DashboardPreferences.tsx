"use client";

import { useTranslations } from "next-intl";
import { type ReactNode, useCallback, useEffect, useMemo, useState, useTransition } from "react";
import { Toast } from "@/components/ui";
import { usePathname, useRouter } from "@/i18n/navigation";
import { DEFAULT_APPEARANCE } from "../account.constants";
import type { PreferencesChange, PreferencesInput, PreferencesNotice } from "../account.types";
import { savePreferencesAction } from "../actions/save-preferences.action";
import { DashboardPreferencesContext, type SavePreferencesOptions } from "../hooks/use-dashboard-preferences";

// The dashboard's root (plan, 8.7 and v194): the account's settings, which
// Account and the header's switchers change. Its theme and card shadow, as
// data-theme and data-card-shadow, dress every token and card under it. Each
// change shows at once and is sent whole, as the API takes it; a failure puts
// everything back and says so, and a new language moves the page to it. One
// change at a time. The public pages (the landing, the demo, sign-in) have the
// visitor's own theme instead (components/theme), which they put back when
// the dashboard leaves.
export function DashboardPreferences({
  initial,
  children,
}: {
  initial: PreferencesInput | null;
  children: ReactNode;
}) {
  const t = useTranslations("account");
  const router = useRouter();
  const pathname = usePathname();
  const [preferences, setPreferences] = useState(initial);
  const [notice, setNotice] = useState<PreferencesNotice | null>(null);
  const [isSaving, startSaving] = useTransition();
  // Light with no card shadow while the settings couldn't be read.
  const { theme, card_shadow: cardShadow } = preferences ?? DEFAULT_APPEARANCE;

  // Clerk draws its menu and its screens under <body>, outside this element:
  // while the dashboard is open, <html> wears its theme too, until it leaves.
  useEffect(() => {
    const html = document.documentElement;
    html.dataset.theme = theme;
    return () => {
      delete html.dataset.theme;
    };
  }, [theme]);

  const save = useCallback(
    (change: PreferencesChange, { base, isAnnounced = false }: SavePreferencesOptions = {}) => {
      const start = preferences ?? base;
      if (isSaving || start === undefined) return;
      const before = preferences;
      const next = { ...start, ...change };
      setPreferences(next);
      startSaving(async () => {
        const result = await savePreferencesAction(next);
        if (!result.ok) {
          setPreferences(before);
          setNotice("failed");
          return;
        }
        if (next.locale !== start.locale) {
          // The page's query stays (plan, 7m), such as a search in Documents.
          router.replace(`${pathname}${window.location.search}`, { locale: next.locale });
          return;
        }
        if (isAnnounced) setNotice("saved");
      });
    },
    [preferences, isSaving, pathname, router],
  );

  // Stable, so the toast's timer isn't restarted by a render.
  const closeNotice = useCallback(() => setNotice(null), []);
  const value = useMemo(() => ({ preferences, save, isSaving }), [preferences, save, isSaving]);

  return (
    <DashboardPreferencesContext value={value}>
      {/* Its own canvas and text color: the body's resolve in light. */}
      <div data-theme={theme} data-card-shadow={cardShadow} className="flex flex-1 flex-col bg-canvas text-fg">
        {children}
        <Toast
          open={notice !== null}
          onClose={closeNotice}
          tone={notice === "failed" ? "error" : "default"}
          above="bottomBar"
        >
          {notice !== null && t(`notices.${notice}`)}
        </Toast>
      </div>
    </DashboardPreferencesContext>
  );
}
