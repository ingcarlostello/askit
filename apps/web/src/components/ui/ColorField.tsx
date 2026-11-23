"use client";

import { useId, useState } from "react";
import { isPartialHexColor, typedHexColor } from "@/utils/color.utils";
import { FieldMessage } from "./FieldMessage";

type ColorFieldProps = {
  label: string;
  /** "#rrggbb", in lowercase. */
  value: string;
  onValueChange: (color: string) => void;
  /** Colors one tap away, in lowercase, each with its name. */
  presets: { value: string; label: string }[];
  presetsLabel: string;
  hint: string;
  /** Already translated: shown while what's typed can't become a color. */
  error: string;
};

// A color as a swatch, its code to type and colors to pick (design 2f). What's
// typed applies once it's a whole color, and leaving the field puts the
// current one back. The colors are data, so they go inline, not as tokens.
export function ColorField({ label, value, onValueChange, presets, presetsLabel, hint, error }: ColorFieldProps) {
  const fieldId = useId();
  const messageId = useId();
  const [text, setText] = useState(value);
  const [shown, setShown] = useState(value);
  // A suggested color or a save changes the value: the field follows it.
  if (value !== shown) {
    setShown(value);
    setText(value);
  }
  const isWrong = !isPartialHexColor(text);

  function type(typed: string) {
    setText(typed);
    const color = typedHexColor(typed);
    if (color === null) return;
    setShown(color);
    onValueChange(color);
  }

  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={fieldId} className="text-label">
        {label}
      </label>
      <div className="flex flex-wrap items-center gap-3">
        <span aria-hidden className="size-12 shrink-0 rounded-full border border-separator" style={{ backgroundColor: value }} />
        <input
          id={fieldId}
          value={text}
          onChange={(event) => type(event.target.value)}
          onBlur={() => setText(value)}
          autoCapitalize="none"
          autoComplete="off"
          spellCheck={false}
          aria-invalid={isWrong ? true : undefined}
          aria-describedby={messageId}
          className="h-12 w-36 rounded-full bg-inset px-5 font-mono text-body text-fg aria-invalid:inset-ring-2 aria-invalid:inset-ring-danger"
        />
        <div role="radiogroup" aria-label={presetsLabel} className="flex flex-wrap gap-1.5">
          {presets.map((preset) => (
            <label
              key={preset.value}
              title={preset.label}
              className="grid size-11 cursor-pointer place-items-center rounded-full has-checked:ring-2 has-checked:ring-fg has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-ink lg:size-10"
            >
              <input
                type="radio"
                name={fieldId}
                checked={preset.value === value}
                onChange={() => onValueChange(preset.value)}
                className="sr-only"
              />
              <span aria-hidden className="size-8 rounded-full lg:size-7" style={{ backgroundColor: preset.value }} />
              <span className="sr-only">{preset.label}</span>
            </label>
          ))}
        </div>
      </div>
      <FieldMessage id={messageId} error={isWrong ? error : undefined} hint={hint} />
    </div>
  );
}
