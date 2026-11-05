import { useId, type ComponentProps } from "react";
import { cx } from "@/lib/cx";

type TextareaProps = ComponentProps<"textarea"> & {
  label: string;
  hideLabel?: boolean;
  /** White field when the textarea sits on a lime card. */
  onLime?: boolean;
  /** Already translated message shown under the field, as in TextInput. */
  error?: string;
};

export function Textarea({
  label,
  hideLabel = false,
  onLime = false,
  error,
  className,
  rows = 4,
  ...props
}: TextareaProps) {
  const errorId = useId();

  return (
    <label className={cx("flex flex-col gap-2", className)}>
      <span className={cx("text-label", hideLabel && "sr-only")}>
        {label}
      </span>
      <textarea
        rows={rows}
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? errorId : undefined}
        className={cx(
          "w-full resize-y rounded-lg px-4 py-3.5 text-body/[22px] aria-invalid:ring-2 aria-invalid:ring-danger aria-invalid:ring-inset",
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
