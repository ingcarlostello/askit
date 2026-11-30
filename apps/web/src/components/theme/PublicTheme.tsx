"use client";

import { useEffect } from "react";
import { dataThemeFor } from "./public-theme.helpers";
import { readThemeChoice, subscribeToTheme } from "./public-theme.store";

// The public pages' theme on <html>: the visitor's choice, else the system's.
// PublicThemeScript sets it before the first paint; this effect keeps it when
// the visitor moves here from another part (the dashboard, a business's link),
// follows a change in another tab, and takes it off on leaving, as the
// dashboard does with its own. Both are passive effects, so React runs the
// leaving part's cleanup first.
export function PublicTheme() {
  useEffect(() => {
    const html = document.documentElement;
    const apply = () => {
      html.dataset.theme = dataThemeFor(readThemeChoice());
    };
    apply();
    const unsubscribe = subscribeToTheme(apply);
    return () => {
      unsubscribe();
      delete html.dataset.theme;
    };
  }, []);

  return null;
}
