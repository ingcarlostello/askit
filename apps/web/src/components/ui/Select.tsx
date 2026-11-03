import { ChevronDown } from "lucide-react";
import type { ComponentProps } from "react";
import { cx } from "@/lib/cx";

type SelectProps = ComponentProps<"select"> & {
  label: string;
  /** White field when the select sits on a lime card. */
  onLime?: boolean;
};

// Native select styled like the 48px pill input.
export function Select({
  label,
  onLime = false,
  className,
  children,
  ...props
}: SelectProps) {
  return (
    <label className={cx("flex flex-col gap-2", className)}>
      <span className="text-label">{label}</span>
      <span className="relative">
        <select
          className={cx(
            "h-12 w-full cursor-pointer appearance-none rounded-full pr-12 pl-5 text-body",
            onLime ? "bg-white text-black" : "bg-inset text-fg",
          )}
          {...props}
        >
          {children}
        </select>
        <ChevronDown
          size={18}
          aria-hidden
          className={cx(
            "pointer-events-none absolute top-1/2 right-5 -translate-y-1/2",
            onLime ? "text-black" : "text-fg",
          )}
        />
      </span>
    </label>
  );
}
