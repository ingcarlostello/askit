"use client";

import { SegmentedControl } from "@/components/ui";

type SegmentedSettingProps<T extends string> = {
  label: string;
  hint?: string;
  options: { value: T; label: string }[];
  value: T;
  onValueChange: (value: T) => void;
};

// One of Account's settings with a segmented control: its name above, a note
// below (design 2j). The group's own name is its aria-label, so the visible one
// is only seen.
export function SegmentedSetting<T extends string>({
  label,
  hint,
  options,
  value,
  onValueChange,
}: SegmentedSettingProps<T>) {
  return (
    <div className="flex flex-col gap-2">
      <span aria-hidden className="text-label">
        {label}
      </span>
      <SegmentedControl label={label} options={options} value={value} onValueChange={onValueChange} />
      {hint && <p className="text-caption text-fg-muted">{hint}</p>}
    </div>
  );
}
