import type { ReactNode } from "react";
import { cx } from "@/lib/cx";

// Hatched block, a short message, an optional detail and one main action.
export function EmptyState({
  message,
  detail,
  action,
  className,
}: {
  message: ReactNode;
  detail?: ReactNode;
  action?: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cx(
        "flex flex-col items-center gap-4 rounded-lg bg-control p-4 text-center",
        className,
      )}
    >
      <div aria-hidden className="h-20 w-full rounded-md bg-hatch opacity-50" />
      <p className="max-w-xs text-body-sm text-fg">{message}</p>
      {detail && <p className="max-w-105 text-label text-fg-muted">{detail}</p>}
      {action}
    </div>
  );
}
