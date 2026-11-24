import type { ReactNode } from "react";
import { cx } from "@/lib/cx";

export type Status = "ready" | "processing" | "warning" | "error";

const dot: Record<Status, string> = {
  ready: "bg-fg",
  processing: "bg-neutral",
  warning: "bg-warning",
  error: "bg-danger",
};

// Color never goes alone: the dot always comes with a text label. Without a
// status, only the label (Billing's "Active").
export function StatusBadge({
  status,
  on = "card",
  children,
  className,
}: {
  status?: Status;
  /** Control color on a card; raised (white) on an inset block, like a list row. */
  on?: "card" | "inset";
  children: ReactNode;
  className?: string;
}) {
  return (
    <span
      className={cx(
        "inline-flex h-7 items-center gap-2 rounded-full px-3 text-label whitespace-nowrap text-fg",
        on === "card" ? "bg-control" : "bg-raised",
        className,
      )}
    >
      {status && <span aria-hidden className={cx("size-2 rounded-full", dot[status])} />}
      {children}
    </span>
  );
}
