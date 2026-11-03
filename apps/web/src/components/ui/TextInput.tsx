import type { ComponentProps } from "react";
import { cx } from "@/lib/cx";

type TextInputProps = Omit<ComponentProps<"input">, "size"> & {
  label: string;
  /** Keeps the label for screen readers only. */
  hideLabel?: boolean;
};

// 48px pill, 16px text so iOS does not zoom in.
export function TextInput({
  label,
  hideLabel = false,
  className,
  type = "text",
  ...props
}: TextInputProps) {
  return (
    <label className={cx("flex flex-col gap-2", className)}>
      <span className={cx("text-label text-fg", hideLabel && "sr-only")}>
        {label}
      </span>
      <input
        type={type}
        className="h-12 w-full rounded-full bg-inset px-5 text-body text-fg placeholder:text-fg-muted"
        {...props}
      />
    </label>
  );
}
