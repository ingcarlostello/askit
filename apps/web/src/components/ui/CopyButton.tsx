"use client";

import { useEffect, useState } from "react";
import { buttonStyles } from "./Button";
import { appIcons } from "./icons";

// How long the button says it copied.
const COPIED_MS = 2000;

type CopyButtonProps = {
  value: string;
  /** Already translated: "Copy", "Copy code". */
  label: string;
  /** Already translated: "Copied". */
  copiedLabel: string;
  variant?: "primary" | "secondary";
  /** Secondary is the control color on a card and raised (white) on an inset block. */
  on?: "card" | "inset";
  disabled?: boolean;
};

// Copies `value` to the clipboard (design 2f) and says so for two seconds,
// screen readers included. If the browser refuses, nothing claims it copied:
// the value stays on screen to copy by hand.
export function CopyButton({ value, label, copiedLabel, variant = "secondary", on, disabled }: CopyButtonProps) {
  const [isCopied, setCopied] = useState(false);

  // An effect only to clear the timer if the button goes away first.
  useEffect(() => {
    if (!isCopied) return;
    const timer = window.setTimeout(() => setCopied(false), COPIED_MS);
    return () => window.clearTimeout(timer);
  }, [isCopied]);

  async function copy() {
    const copied = await navigator.clipboard.writeText(value).then(
      () => true,
      () => false,
    );
    setCopied(copied);
  }

  const Icon = isCopied ? appIcons.copied : appIcons.copy;
  return (
    <button type="button" onClick={copy} disabled={disabled} className={buttonStyles({ variant, on })}>
      <Icon size={16} aria-hidden />
      {isCopied ? copiedLabel : label}
      <span role="status" className="sr-only">
        {isCopied ? copiedLabel : ""}
      </span>
    </button>
  );
}
