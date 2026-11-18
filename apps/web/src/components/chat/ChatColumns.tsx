import type { ReactNode } from "react";
import { cx } from "@/lib/cx";

type ChatColumnsProps = {
  chat: ReactNode;
  sources: ReactNode;
  /** The chat fills a phone's screen, its question box at the bottom (the link, design 2e). */
  fullScreenOnPhone?: boolean;
};

// The chat and, on desktop, its sources beside it, kept in view while the
// chat scrolls (design 2b). Below desktop the sources open in a sheet.
export function ChatColumns({ chat, sources, fullScreenOnPhone = false }: ChatColumnsProps) {
  return (
    <div className={cx("flex flex-col gap-4 lg:flex-row lg:items-start", fullScreenOnPhone && "max-sm:flex-1")}>
      <div
        className={cx("min-w-0 lg:grow-8 lg:basis-130", fullScreenOnPhone && "max-sm:flex max-sm:flex-1 max-sm:flex-col")}
      >
        {chat}
      </div>
      <div className="hidden min-w-0 lg:sticky lg:top-4 lg:block lg:grow-4 lg:basis-75">{sources}</div>
    </div>
  );
}
