import type { ComponentProps } from "react";
import { cx } from "@/lib/cx";

type TextareaProps = ComponentProps<"textarea"> & {
  label: string;
  hideLabel?: boolean;
  /** White field when the textarea sits on a lime card. */
  onLime?: boolean;
};

export function Textarea({
  label,
  hideLabel = false,
  onLime = false,
  className,
  rows = 4,
  ...props
}: TextareaProps) {
  return (
    <label className={cx("flex flex-col gap-2", className)}>
      <span className={cx("text-label", hideLabel && "sr-only")}>
        {label}
      </span>
      <textarea
        rows={rows}
        className={cx(
          "w-full resize-y rounded-lg px-4 py-3.5 text-body/[22px]",
          // Lime stays lime in dark mode, so its field stays white with black text.
          onLime
            ? "bg-white text-black placeholder:text-black/55"
            : "bg-inset text-fg placeholder:text-fg-muted",
        )}
        {...props}
      />
    </label>
  );
}
