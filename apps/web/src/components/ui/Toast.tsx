"use client";

import { useEffect, type ReactNode } from "react";
import { cx } from "@/lib/cx";

type ToastProps = {
  open: boolean;
  onClose: () => void;
  tone?: "default" | "error";
  /** Below desktop, sits above the bottom bar, or above it and a page's
   * actions (the Assistant's Save). */
  above?: "bottomBar" | "bottomBarActions";
  children: ReactNode;
};

const BOTTOM = {
  page: "bottom-6",
  bottomBar: "bottom-24 lg:bottom-6",
  bottomBarActions: "bottom-56 sm:bottom-24 lg:bottom-6",
} as const;

const DURATION_MS = 4000;

// Dark pill at the bottom center for 4 seconds. The live region stays
// mounted so screen readers announce each new message.
export function Toast({
  open,
  onClose,
  tone = "default",
  above,
  children,
}: ToastProps) {
  useEffect(() => {
    if (!open) return;
    const timer = setTimeout(onClose, DURATION_MS);
    return () => clearTimeout(timer);
  }, [open, onClose]);

  return (
    <div
      role="status"
      aria-live="polite"
      className={cx(
        "pointer-events-none fixed inset-x-0 z-50 flex justify-center px-4",
        BOTTOM[above ?? "page"],
      )}
    >
      {open && (
        <div className="pointer-events-auto inline-flex min-h-11 items-center gap-2.5 rounded-full bg-inverse px-5 py-3 text-body-sm text-on-inverse motion-safe:animate-toast-in">
          {tone === "error" && (
            <span aria-hidden className="size-2 shrink-0 rounded-full bg-danger" />
          )}
          {children}
        </div>
      )}
    </div>
  );
}
