import type { ReactNode } from "react";
import { cx } from "@/lib/cx";

export type BarChartBar = {
  key: string;
  value: number;
  /** Today, or the one value the chart points at: hatched (design 2i). */
  isHighlighted?: boolean;
  /** A day still to come: its place stays, empty. */
  isPending?: boolean;
  /** Shown above the bar while the pointer is over its column, such as its value in a ValueTag. */
  tag?: ReactNode;
};

type BarChartProps = {
  bars: readonly BarChartBar[];
  /** The whole chart, read aloud as one image: what it counts and its total. */
  label: string;
  /** Above the highlighted bar, always: its value, in a ValueTag. */
  highlightTag?: ReactNode;
  /** Under the baseline, spread from the first bar to the last. */
  ticks?: readonly ReactNode[];
  /** The plot's height; 96 px, and 120 px from tablet up, when not given. */
  className?: string;
};

// The smallest share a bar shows, so a single question still stands out.
const MIN_HEIGHT_PERCENT = 10;

// The dashboard's one chart (designs 2h and 2i): solid bars in the inverse
// tone (dark in light mode) from one baseline, so the view's lime stays on its
// lime card; no axis or grid. Each bar is as tall as its share of the largest;
// a value of 0 is a thin line.
export function BarChart({ bars, label, highlightTag, ticks, className }: BarChartProps) {
  const most = Math.max(1, ...bars.map((bar) => bar.value));
  const hasTags = bars.some((bar) => bar.tag !== undefined);

  return (
    <div role="img" aria-label={label} className="flex flex-col gap-2">
      <div
        aria-hidden
        className={cx(
          "flex items-end border-b border-separator",
          className ?? "h-24 sm:h-30",
          // Room for the tag above the tallest bar.
          hasTags && "pt-8",
          // Ninety bars need thinner gaps to stay visible on a phone.
          bars.length > 30 ? "gap-px" : "gap-0.75 sm:gap-1",
        )}
      >
        {bars.map((bar) => (
          <div
            key={bar.key}
            className="group/bar flex h-full min-w-0 flex-1 flex-col items-center justify-end gap-1.5"
          >
            {bar.isHighlighted && highlightTag}
            {!bar.isPending && (
              <span
                className={cx(
                  "relative w-full rounded-t-sm",
                  bar.value <= 0 ? "h-1 bg-separator" : bar.isHighlighted ? "bg-hatch" : "bg-inverse",
                )}
                style={
                  bar.value > 0
                    ? { height: `${Math.max(MIN_HEIGHT_PERCENT, Math.round((bar.value / most) * 100))}%` }
                    : undefined
                }
              >
                {bar.tag !== undefined && (
                  <span className="pointer-events-none absolute bottom-full left-1/2 mb-1.5 hidden -translate-x-1/2 group-hover/bar:block">
                    {bar.tag}
                  </span>
                )}
              </span>
            )}
          </div>
        ))}
      </div>
      {ticks && (
        <div aria-hidden className="flex justify-between gap-2 text-caption text-fg-muted tabular-nums">
          {ticks.map((tick, index) => (
            // Ticks are placed, not reordered: their place is their key.
            <span key={index}>{tick}</span>
          ))}
        </div>
      )}
    </div>
  );
}
