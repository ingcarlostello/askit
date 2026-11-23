"use client";

import { useId, useState } from "react";
import { cx } from "@/lib/cx";

type ToggleProps = {
  label: string;
  checked?: boolean;
  defaultChecked?: boolean;
  onCheckedChange?: (checked: boolean) => void;
  /** Can't change now; dimmed, as the other controls (design 2f). */
  disabled?: boolean;
  className?: string;
};

// 48 × 28 switch: lime when on, grey when off, 22px white knob.
export function Toggle({
  label,
  checked,
  defaultChecked = false,
  onCheckedChange,
  disabled = false,
  className,
}: ToggleProps) {
  const [internal, setInternal] = useState(defaultChecked);
  const on = checked ?? internal;
  const labelId = useId();

  function toggle() {
    if (disabled) return;
    setInternal(!on);
    onCheckedChange?.(!on);
  }

  return (
    <span className={cx("inline-flex items-center gap-3", disabled && "opacity-40", className)}>
      <button
        type="button"
        role="switch"
        aria-checked={on}
        aria-labelledby={labelId}
        disabled={disabled}
        onClick={toggle}
        className={cx(
          "relative h-7 w-12 shrink-0 cursor-pointer rounded-full transition-colors duration-200 ease-out disabled:cursor-default",
          on ? "bg-lime" : "bg-neutral",
        )}
      >
        <span
          aria-hidden
          className={cx(
            "absolute top-[3px] left-[3px] size-[22px] rounded-full bg-white transition-transform duration-200 ease-out",
            on && "translate-x-5",
          )}
        />
      </button>
      <span id={labelId} className="text-body-sm text-fg" onClick={toggle}>
        {label}
      </span>
    </span>
  );
}
