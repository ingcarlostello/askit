import { cx } from "@/lib/cx";

type ProgressBarProps = {
  /** The share used or done, 0–1; outside that range it stays in its track. */
  value: number;
  /** What it sits on: an inset or control block, a card, or the dark card. */
  on?: "inset" | "card" | "dark";
  /** Lime for space and uploads; text color or grey for a passage's relevance. */
  tone?: "lime" | "fg" | "neutral";
  className?: string;
};

const TRACK = { inset: "bg-raised", card: "bg-inset", dark: "bg-on-inverse/16" } as const;
const FILL = { lime: "bg-lime", fg: "bg-fg", neutral: "bg-neutral" } as const;

// A thin rounded bar (design 2a). The text beside it already says the share,
// so screen readers skip it.
export function ProgressBar({ value, on = "inset", tone = "lime", className }: ProgressBarProps) {
  const share = Math.min(Math.max(value, 0), 1);

  return (
    <span aria-hidden className={cx("block h-1.5 overflow-hidden rounded-full", TRACK[on], className)}>
      <span className={cx("block h-full rounded-full", FILL[tone])} style={{ width: `${share * 100}%` }} />
    </span>
  );
}
