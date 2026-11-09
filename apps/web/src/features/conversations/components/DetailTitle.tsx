"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { takeDetailFocusRequest } from "../conversations.store";

// The detail's title. When the owner has just picked this conversation it
// takes the focus: screen readers announce what opened, and the keyboard
// goes on from there. An effect, since focus only exists in the browser.
export function DetailTitle({ id, children }: { id: string; children: ReactNode }) {
  const ref = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    if (takeDetailFocusRequest()) ref.current?.focus();
  }, []);

  return (
    <h2 ref={ref} id={id} tabIndex={-1} className="text-card-title outline-none">
      {children}
    </h2>
  );
}
