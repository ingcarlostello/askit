"use client";

import { type ReactNode, useEffect, useRef, useState } from "react";
import { appIcons, Button } from "@/components/ui";

type GroupWordingsProps = {
  /** Each wording, most recent first, as the server rendered it. */
  items: { key: string; content: ReactNode }[];
  /** How many show before "Show N more". */
  shown: number;
  moreLabel: string;
  /** Said once all of them show, when the group has more than the API sends. */
  footnote?: string;
};

// A group's wordings: the most recent first, the rest behind "Show N more".
// Opening them moves the focus to the first one that appears, so the keyboard
// and screen readers go on from there; an effect, since focus only exists in
// the browser.
export function GroupWordings({ items, shown, moreLabel, footnote }: GroupWordingsProps) {
  const [isOpen, setIsOpen] = useState(false);
  const firstMore = useRef<HTMLLIElement>(null);
  const hasMore = items.length > shown;

  useEffect(() => {
    if (isOpen) firstMore.current?.focus();
  }, [isOpen]);

  return (
    <>
      <ul className="flex flex-col gap-2">
        {(isOpen ? items : items.slice(0, shown)).map((item, index) => (
          <li
            key={item.key}
            ref={index === shown ? firstMore : undefined}
            tabIndex={index === shown ? -1 : undefined}
            className="outline-none"
          >
            {item.content}
          </li>
        ))}
      </ul>
      {hasMore && !isOpen && (
        <Button variant="secondary" className="self-start" onClick={() => setIsOpen(true)}>
          {moreLabel}
          <appIcons.chevron size={16} aria-hidden />
        </Button>
      )}
      {(isOpen || !hasMore) && footnote && <p className="text-caption text-fg-muted">{footnote}</p>}
    </>
  );
}
