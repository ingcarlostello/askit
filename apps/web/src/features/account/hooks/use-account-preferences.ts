import { useCallback, useState, useTransition } from "react";
import { usePathname, useRouter } from "@/i18n/navigation";
import { savePreferencesAction } from "../actions/save-preferences.action";
import type { PreferencesChange, PreferencesInput, PreferencesNotice } from "../account.types";
import { useDashboardAppearance } from "./use-dashboard-appearance";

// Account's settings (design 2j), kept whole as the API takes them, so a change
// in one card never undoes another's. Each change shows at once: the theme and
// the card shadow on the whole dashboard. Once saved, a new language moves the
// page to it; a failure puts everything back and says so. One change at a time.
export function useAccountPreferences(initial: PreferencesInput) {
  const router = useRouter();
  const pathname = usePathname();
  const dashboard = useDashboardAppearance();
  const [preferences, setPreferences] = useState(initial);
  const [notice, setNotice] = useState<PreferencesNotice | null>(null);
  const [isSaving, startSaving] = useTransition();

  function show(next: PreferencesInput) {
    setPreferences(next);
    dashboard?.setAppearance({ theme: next.theme, card_shadow: next.card_shadow });
  }

  function save(change: PreferencesChange) {
    if (isSaving) return;
    const previous = preferences;
    const next = { ...previous, ...change };
    show(next);
    startSaving(async () => {
      const result = await savePreferencesAction(next);
      if (!result.ok) {
        show(previous);
        setNotice("failed");
        return;
      }
      if (next.locale !== previous.locale) {
        router.replace(pathname, { locale: next.locale });
        return;
      }
      setNotice("saved");
    });
  }

  // Stable, so the toast's timer isn't restarted by a render.
  const closeNotice = useCallback(() => setNotice(null), []);

  return { preferences, save, isSaving, notice, closeNotice };
}
