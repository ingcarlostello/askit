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

export type BarChartLine = {
  value: number;
  /** At the line's right end. */
  label: ReactNode;
  isDashed?: boolean;
};

type BarChartProps = {
  bars: readonly BarChartBar[];
  /** The whole chart, read aloud as one image: what it counts and its total. */
  label: string;
  /** Above the highlighted bar, always: its value, in a ValueTag. */
  highlightTag?: ReactNode;
  /** Under the baseline, spread from the first bar to the last. */
  ticks?: readonly ReactNode[];
  /** The value at the plot's top, such as a limit; the largest bar's when not given. */
  max?: number;
  /** Across the plot, such as the limit and its 80 % (design 2i). */
  lines?: readonly BarChartLine[];
  /** The plot's height; 96 px, and 120 px from tablet up, when not given. */
  className?: string;
};

// The smallest share a bar shows against the largest one, so a single
// question still stands out. Against a given top, a bar keeps its true height.
const MIN_HEIGHT_PERCENT = 10;

// The dashboard's one chart (designs 2h and 2i): solid bars in the inverse
// tone (dark in light mode) from one baseline, so the view's lime stays on its
// lime card; no axis or grid. Each bar is as tall as its share of the top; a
// value of 0 is a thin line.
export function BarChart({ bars, label, highlightTag, ticks, max, lines, className }: BarChartProps) {
  const top = max ?? Math.max(1, ...bars.map((bar) => bar.value));
  const hasTags = bars.some((bar) => bar.tag !== undefined);
  const share = (value: number) => Math.min(100, (value / top) * 100);
  const height = (value: number) =>
    max === undefined ? Math.max(MIN_HEIGHT_PERCENT, Math.round(share(value))) : share(value);

  return (
    <div role="img" aria-label={label} className="flex flex-col gap-2">
      <div
        aria-hidden
        className={cx(
          "border-b border-separator",
          className ?? "h-24 sm:h-30",
          // Room for the tag above the tallest bar.
          hasTags && "pt-8",
        )}
      >
        <div
          className={cx(
            "relative flex h-full items-end",
            // Ninety bars need thinner gaps to stay visible on a phone.
            bars.length > 30 ? "gap-px" : "gap-0.75 sm:gap-1",
          )}
        >
          {lines?.map((line) => (
            <span
              key={line.value}
              className={cx("absolute inset-x-0 border-t border-neutral", line.isDashed && "border-dashed")}
              style={{ bottom: `${share(line.value)}%` }}
            >
              <span className="absolute right-0 bottom-0.5 text-caption text-fg-muted tabular-nums">
                {line.label}
              </span>
            </span>
          ))}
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
                  style={bar.value > 0 ? { height: `${height(bar.value)}%`, minHeight: 2 } : undefined}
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
