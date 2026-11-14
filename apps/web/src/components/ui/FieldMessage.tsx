import { cx } from "@/lib/cx";

type FieldMessageProps = {
  id: string;
  /** Already translated; it takes the hint's place, with a red dot. */
  error?: string;
  /** Muted, or with an amber dot when it warns (design 2d). */
  hint?: string;
  warning?: boolean;
  /** At the end of the line, e.g. "120 / 300". */
  counter?: string;
};

// The line under a field: its error, or else its hint, and a counter.
export function FieldMessage({ id, error, hint, warning = false, counter }: FieldMessageProps) {
  const text = error ?? hint;
  if (!text && !counter) return null;
  const dot = error ? "bg-danger" : warning ? "bg-warning" : null;

  return (
    <span id={id} className="flex items-start justify-between gap-3 text-label">
      <span className={cx("flex items-start gap-2", !dot && "text-fg-muted")}>
        {dot && text && <span aria-hidden className={cx("mt-1.25 size-2 shrink-0 rounded-full", dot)} />}
        {text}
      </span>
      {counter && <span className="shrink-0 text-fg-muted tabular-nums">{counter}</span>}
    </span>
  );
}
