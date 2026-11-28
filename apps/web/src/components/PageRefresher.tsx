"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

// How often the page is read again while something on it is in progress.
const REFRESH_INTERVAL_MS = 4000;

// While something the page shows is in progress, such as a document queued or
// processing, reads the page again every few seconds; each read also lets the
// API queue again a stuck document (ADR 0003). It stops once nothing is in
// progress, and skips hidden tabs. A timer, not the initial data, so useEffect
// is the right tool here (rules, 3).
export function PageRefresher({ isActive }: { isActive: boolean }) {
  const router = useRouter();

  useEffect(() => {
    if (!isActive) return;
    const timer = window.setInterval(() => {
      if (document.visibilityState === "visible") router.refresh();
    }, REFRESH_INTERVAL_MS);
    return () => window.clearInterval(timer);
  }, [isActive, router]);

  return null;
}
