import { cx } from "@/lib/cx";
import { DEMO_BUSINESS_COLORS } from "../demo.constants";
import type { DemoBusinessSlug } from "../demo.types";

type BusinessAvatarProps = {
  business: DemoBusinessSlug;
  initials: string;
  className?: string;
};

// A demo business's initials on its own color (designs 2c and 2k). Decoration
// only: its name is always written beside it.
export function BusinessAvatar({ business, initials, className }: BusinessAvatarProps) {
  return (
    <span
      aria-hidden
      className={cx(
        "grid shrink-0 place-items-center rounded-full font-medium text-white",
        DEMO_BUSINESS_COLORS[business],
        className,
      )}
    >
      {initials}
    </span>
  );
}
