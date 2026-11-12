import { cx } from "@/lib/cx";

// A demo business's initials on its color (design 2c). Decoration only: its
// name is always written beside it.
export function BusinessAvatar({ initials, className }: { initials: string; className?: string }) {
  return (
    <span
      aria-hidden
      className={cx(
        "grid shrink-0 place-items-center rounded-full bg-demo-brand font-medium text-white",
        className,
      )}
    >
      {initials}
    </span>
  );
}
