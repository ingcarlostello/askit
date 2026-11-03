"use client";

import { useEffect, type ReactNode } from "react";
import { cx } from "@/lib/cx";

type ToastProps = {
  open: boolean;
  onClose: () => void;
  tone?: "default" | "error";
  /** On mobile, sits above the bottom bar. */
  aboveBottomBar?: boolean;
  children: ReactNode;
};

const DURATION_MS = 4000;

// Dark pill at the bottom center for 4 seconds. The live region stays
// mounted so screen readers announce each new message.
export function Toast({
  open,
  onClose,
  tone = "default",
  aboveBottomBar = false,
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
        aboveBottomBar ? "bottom-24 lg:bottom-6" : "bottom-6",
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
