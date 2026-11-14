import { useId, type ComponentProps } from "react";
import { cx } from "@/lib/cx";
import { FieldMessage } from "./FieldMessage";

type TextInputProps = Omit<ComponentProps<"input">, "size"> & {
  label: string;
  /** Keeps the label for screen readers only; "fromTablet" shows it on mobile only. */
  hideLabel?: boolean | "fromTablet";
  /** White field when the input sits on a lime card. */
  onLime?: boolean;
  /** Already translated message shown under the field. */
  error?: string;
  /** Already translated help under the field while there's no error. */
  hint?: string;
  /** The hint warns: an amber dot. */
  warning?: boolean;
};

// 48px pill, 16px text so iOS does not zoom in.
export function TextInput({
  label,
  hideLabel = false,
  onLime = false,
  error,
  hint,
  warning,
  className,
  type = "text",
  ...props
}: TextInputProps) {
  const messageId = useId();

  // The message sits outside the label: it describes the field, it isn't its name.
  return (
    <div className={cx("flex flex-col gap-2", className)}>
      <label className="flex flex-col gap-2">
        <span
          className={cx(
            "text-label",
            hideLabel === true && "sr-only",
            hideLabel === "fromTablet" && "sm:sr-only",
          )}
        >
          {label}
        </span>
        <input
          type={type}
          aria-invalid={error ? true : undefined}
          aria-describedby={error || hint ? messageId : undefined}
          className={cx(
            "h-12 w-full rounded-full px-5 text-body aria-invalid:inset-ring-2 aria-invalid:inset-ring-danger",
            // Lime stays lime in dark mode, so its field stays white with black text.
            onLime
              ? "bg-white text-black placeholder:text-black/55"
              : "bg-inset text-fg placeholder:text-fg-muted",
          )}
          {...props}
        />
      </label>
      <FieldMessage id={messageId} error={error} hint={hint} warning={warning} />
    </div>
  );
}
