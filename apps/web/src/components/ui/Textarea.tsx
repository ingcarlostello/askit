import { useId, type ComponentProps } from "react";
import { cx } from "@/lib/cx";
import { FieldMessage } from "./FieldMessage";

type TextareaProps = ComponentProps<"textarea"> & {
  label: string;
  hideLabel?: boolean;
  /** White field when the textarea sits on a lime card. */
  onLime?: boolean;
  /** Already translated message shown under the field, as in TextInput. */
  error?: string;
  /** Already translated help under the field while there's no error. */
  hint?: string;
  /** The hint warns: an amber dot. */
  warning?: boolean;
  /** At the end of the line under the field, e.g. "120 / 300". */
  counter?: string;
};

export function Textarea({
  label,
  hideLabel = false,
  onLime = false,
  error,
  hint,
  warning,
  counter,
  className,
  rows = 4,
  ...props
}: TextareaProps) {
  const messageId = useId();

  // The message sits outside the label: it describes the field, it isn't its name.
  return (
    <div className={cx("flex flex-col gap-2", className)}>
      <label className="flex flex-col gap-2">
        <span className={cx("text-label", hideLabel && "sr-only")}>{label}</span>
        <textarea
          rows={rows}
          aria-invalid={error ? true : undefined}
          aria-describedby={error || hint || counter ? messageId : undefined}
          className={cx(
            "w-full resize-y rounded-lg px-4 py-3.5 text-body/[22px] aria-invalid:inset-ring-2 aria-invalid:inset-ring-danger",
            // Lime stays lime in dark mode, so its field stays white with black text.
            onLime
              ? "bg-white text-black placeholder:text-black/55"
              : "bg-inset text-fg placeholder:text-fg-muted",
          )}
          {...props}
        />
      </label>
      <FieldMessage id={messageId} error={error} hint={hint} warning={warning} counter={counter} />
    </div>
  );
}
