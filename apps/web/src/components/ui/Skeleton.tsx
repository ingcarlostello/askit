import { cx } from "@/lib/cx";

// Grey block shaped like the final content. Soft opacity pulse, no shimmer,
// and no motion at all with prefers-reduced-motion.
export function Skeleton({ className }: { className?: string }) {
  return (
    <span
      aria-hidden
      className={cx(
        "block rounded-full bg-inset motion-safe:animate-pulse",
        className,
      )}
    />
  );
}
