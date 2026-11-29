import type { ComponentProps, ReactNode } from "react";
import { cx } from "@/lib/cx";
import { Card } from "./Card";

// Mobile: the cards swipe sideways. Tablet: they share the row. Desktop: a
// three-column grid that a row below can reuse, so their edges line up
// (design 2a).
const ROW =
  "-mx-4 flex snap-x snap-mandatory gap-3 overflow-x-auto px-4 py-1 sm:mx-0 sm:flex-wrap sm:gap-4 sm:overflow-visible sm:p-0 lg:grid lg:grid-cols-3";
// Relative, so text only screen readers get (`sr-only`, absolutely placed)
// stays inside the swiping row instead of widening the page.
const CARD =
  "relative flex min-h-37.5 w-59 shrink-0 snap-start flex-col gap-3 sm:min-h-45 sm:w-auto sm:shrink sm:grow sm:basis-65 sm:gap-4";
const NUMBER = "text-display sm:text-kpi-hero";

export function KpiRow({ className, ...props }: ComponentProps<"div">) {
  return <div className={cx(ROW, className)} {...props} />;
}

// A card sized for the row; a skeleton fills it with its own blocks.
export function KpiCard({ className, ...props }: ComponentProps<typeof Card>) {
  return <Card className={cx(CARD, className)} {...props} />;
}

type KpiProps = {
  label: ReactNode;
  /** The number, with its unit if it has one. */
  value: ReactNode;
  caption: ReactNode;
  /** Under the caption, such as a ProgressBar. */
  footer?: ReactNode;
  /** At most one dark card per view. */
  tone?: "default" | "dark";
  "aria-label"?: string;
};

// One figure of the row: its label on top, the number and its caption at the
// bottom.
export function Kpi({ label, value, caption, footer, tone = "default", "aria-label": ariaLabel }: KpiProps) {
  const isDark = tone === "dark";

  return (
    <KpiCard tone={tone} aria-label={ariaLabel}>
      <span className={cx("text-label", isDark && "text-on-inverse/60")}>{label}</span>
      <div className={cx("mt-auto flex flex-col", footer ? "gap-2.5" : "gap-1.5")}>
        <p className={NUMBER}>{value}</p>
        <p className={cx("text-caption", isDark ? "text-on-inverse/60" : "text-fg-muted")}>{caption}</p>
        {footer}
      </div>
    </KpiCard>
  );
}
