import type { ComponentProps } from "react";
import { cx } from "@/lib/cx";

type CardProps = ComponentProps<"section"> & {
  /** At most one dark and one lime card per view. */
  tone?: "default" | "dark" | "lime";
};

// Radius 24, no border. The shadow follows the user's preference
// (--card-shadow, set with data-card-shadow on an ancestor).
export function Card({ tone = "default", className, ...props }: CardProps) {
  return (
    <section
      className={cx(
        "rounded-xl p-4 shadow-card sm:p-5",
        tone === "default" && "bg-card text-fg",
        tone === "dark" && "bg-inverse text-on-inverse",
        tone === "lime" && "bg-lime text-black",
        className,
      )}
      {...props}
    />
  );
}
