import { useId, type ComponentProps } from "react";
import { cx } from "@/lib/cx";

type TextInputProps = Omit<ComponentProps<"input">, "size"> & {
  label: string;
  /** Keeps the label for screen readers only. */
  hideLabel?: boolean;
  /** White field when the input sits on a lime card. */
  onLime?: boolean;
  /** Already translated message shown under the field. */
  error?: string;
};

// 48px pill, 16px text so iOS does not zoom in.
export function TextInput({
  label,
  hideLabel = false,
  onLime = false,
  error,
  className,
  type = "text",
  ...props
}: TextInputProps) {
  const errorId = useId();

  return (
    <label className={cx("flex flex-col gap-2", className)}>
      <span className={cx("text-label", hideLabel && "sr-only")}>{label}</span>
      <input
        type={type}
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? errorId : undefined}
        className={cx(
          "h-12 w-full rounded-full px-5 text-body aria-invalid:ring-2 aria-invalid:ring-danger aria-invalid:ring-inset",
          // Lime stays lime in dark mode, so its field stays white with black text.
          onLime
            ? "bg-white text-black placeholder:text-black/55"
            : "bg-inset text-fg placeholder:text-fg-muted",
        )}
        {...props}
      />
      {error && (
        <span id={errorId} className="flex items-center gap-2 text-label">
          <span aria-hidden className="size-2 shrink-0 rounded-full bg-danger" />
          {error}
        </span>
      )}
    </label>
  );
}
