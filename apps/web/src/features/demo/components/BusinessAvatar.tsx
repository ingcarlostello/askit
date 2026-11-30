import Image from "next/image";
import { cx } from "@/lib/cx";
import { DEMO_BUSINESS_LOGOS } from "../demo.constants";
import type { DemoBusinessSlug } from "../demo.types";

type BusinessAvatarProps = {
  business: DemoBusinessSlug;
  className?: string;
};

// A demo business's logo, a circle in its own color (design 2k). Decoration
// only: its name is always written beside it.
export function BusinessAvatar({ business, className }: BusinessAvatarProps) {
  return (
    <Image
      src={DEMO_BUSINESS_LOGOS[business]}
      alt=""
      aria-hidden
      width={56}
      height={56}
      unoptimized
      className={cx("shrink-0 rounded-full", className)}
    />
  );
}
