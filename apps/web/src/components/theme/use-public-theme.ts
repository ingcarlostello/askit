import { useCallback, useSyncExternalStore } from "react";
import type { StoredTheme } from "./public-theme.helpers";
import { readThemeInEffect, saveThemeChoice, subscribeToTheme } from "./public-theme.store";

// The server can't know the theme: null until the page hydrates.
function serverSnapshot(): null {
  return null;
}

// The theme in effect on the public pages, and the switch to the other one,
// which becomes the visitor's choice.
export function usePublicTheme(): { theme: StoredTheme | null; toggle: () => void } {
  const theme = useSyncExternalStore(subscribeToTheme, readThemeInEffect, serverSnapshot);
  const toggle = useCallback(() => {
    saveThemeChoice(readThemeInEffect() === "dark" ? "light" : "dark");
  }, []);
  return { theme, toggle };
}
