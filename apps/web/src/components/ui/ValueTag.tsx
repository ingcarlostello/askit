import type { ReactNode } from "react";
import { cx } from "@/lib/cx";

// The one highlighted value in a chart: lime, black text.
export function ValueTag({
  children,
  className,
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <span
      className={cx(
        "inline-flex h-6 items-center rounded-sm bg-lime px-2.5 text-micro text-black tabular-nums",
        className,
      )}
    >
      {children}
    </span>
  );
}
