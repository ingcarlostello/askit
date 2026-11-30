"use client";

import { type ReactNode, useEffect, useMemo, useState } from "react";
import type { Appearance } from "../account.types";
import { DashboardAppearanceContext } from "../hooks/use-dashboard-appearance";

// The dashboard's root (plan, 8.7c): the account's theme and card shadow, as
// data-theme and data-card-shadow, so every token and card under it follows
// them. Account changes them at once, and puts them back if saving fails. The
// public pages (the landing, the demo, sign-in) have the visitor's own theme
// instead (components/theme), which they put back when the dashboard leaves.
export function DashboardAppearance({ initial, children }: { initial: Appearance; children: ReactNode }) {
  const [appearance, setAppearance] = useState(initial);

  // Clerk draws its menu and its screens under <body>, outside this element:
  // while the dashboard is open, <html> wears its theme too, until it leaves.
  useEffect(() => {
    const html = document.documentElement;
    html.dataset.theme = appearance.theme;
    return () => {
      delete html.dataset.theme;
    };
  }, [appearance.theme]);

  const value = useMemo(() => ({ appearance, setAppearance }), [appearance]);

  return (
    <DashboardAppearanceContext value={value}>
      {/* Its own canvas and text color: the body's resolve in light. */}
      <div
        data-theme={appearance.theme}
        data-card-shadow={appearance.card_shadow}
        className="flex flex-1 flex-col bg-canvas text-fg"
      >
        {children}
      </div>
    </DashboardAppearanceContext>
  );
}
