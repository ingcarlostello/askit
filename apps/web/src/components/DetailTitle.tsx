"use client";

import { type ComponentProps, useEffect, useRef } from "react";
import { cx } from "@/lib/cx";
import { takeDetailFocusRequest } from "./detail-focus.store";

type DetailTitleProps = Omit<ComponentProps<"h2">, "ref" | "id" | "tabIndex"> & { id: string };

// A detail's title. When the owner has just picked its row it takes the focus:
// screen readers announce what opened, and the keyboard goes on from there. An
// effect, since focus only exists in the browser.
export function DetailTitle({ id, className = "text-card-title", ...props }: DetailTitleProps) {
  const ref = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    if (takeDetailFocusRequest()) ref.current?.focus();
  }, []);

  return <h2 {...props} ref={ref} id={id} tabIndex={-1} className={cx(className, "outline-none")} />;
}
