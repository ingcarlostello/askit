"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { REFRESH_INTERVAL_MS } from "../documents.constants";

// While a document is queued or processing, reads the list again every few
// seconds; each read also lets the API queue again a stuck document (ADR 0003).
// It stops once nothing is in progress, and skips hidden tabs. A timer, not
// the initial data, so useEffect is the right tool here (rules, 3).
export function DocumentsRefresher({ isActive }: { isActive: boolean }) {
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
