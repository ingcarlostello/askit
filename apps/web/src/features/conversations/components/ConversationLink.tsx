"use client";

import type { ComponentProps, MouseEvent } from "react";
import { Link } from "@/i18n/navigation";
import { requestDetailFocus } from "../conversations.store";

// A row that opens its conversation in the detail. The page keeps its scroll:
// the detail's title takes the focus once it's there, which also brings it
// into view on a phone (DetailTitle).
export function ConversationLink(props: ComponentProps<typeof Link>) {
  function onClick(event: MouseEvent<HTMLAnchorElement>) {
    // A click with a modifier opens a new tab; the detail here doesn't change.
    const isPlain =
      event.button === 0 && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey;
    if (isPlain) requestDetailFocus();
  }

  return <Link {...props} scroll={false} onClick={onClick} />;
}
