"use client";

import { useRef, useState, type KeyboardEvent } from "react";
import { cx } from "@/lib/cx";

type Option<T extends string> = { value: T; label: string };

type SegmentedControlProps<T extends string> = {
  label: string;
  options: Option<T>[];
  value?: T;
  defaultValue?: T;
  onValueChange?: (value: T) => void;
  className?: string;
};

// Radio group with arrow-key navigation. Used for with / without documents
// and for the card shadow preference.
export function SegmentedControl<T extends string>({
  label,
  options,
  value,
  defaultValue,
  onValueChange,
  className,
}: SegmentedControlProps<T>) {
  const [internal, setInternal] = useState(defaultValue ?? options[0]?.value);
  const current = value ?? internal;
  const refs = useRef<(HTMLButtonElement | null)[]>([]);

  function select(next: T) {
    setInternal(next);
    onValueChange?.(next);
  }

  function onKeyDown(e: KeyboardEvent, index: number) {
    const step =
      e.key === "ArrowRight" || e.key === "ArrowDown"
        ? 1
        : e.key === "ArrowLeft" || e.key === "ArrowUp"
          ? -1
          : 0;
    if (!step) return;
    e.preventDefault();
    const nextIndex = (index + step + options.length) % options.length;
    select(options[nextIndex].value);
    refs.current[nextIndex]?.focus();
  }

  return (
    <div
      role="radiogroup"
      aria-label={label}
      className={cx(
        "inline-flex w-fit max-w-full gap-1 overflow-x-auto rounded-lg bg-inset p-1",
        className,
      )}
    >
      {options.map((option, i) => {
        const checked = option.value === current;
        return (
          <button
            key={option.value}
            ref={(el) => {
              refs.current[i] = el;
            }}
            type="button"
            role="radio"
            aria-checked={checked}
            tabIndex={checked ? 0 : -1}
            onClick={() => select(option.value)}
            onKeyDown={(e) => onKeyDown(e, i)}
            className={cx(
              // 44px to touch below desktop (rules, 13); the group stays 40px tall on desktop.
              "h-11 cursor-pointer whitespace-nowrap rounded-md px-4 text-body-sm transition duration-200 ease-out lg:h-8",
              checked
                ? "bg-raised text-fg shadow-segment"
                : "text-fg-muted hover:text-fg",
            )}
          >
            {option.label}
          </button>
        );
      })}
    </div>
  );
}
