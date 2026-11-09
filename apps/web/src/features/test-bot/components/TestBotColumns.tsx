import type { ReactNode } from "react";

// The chat and, on desktop, its sources beside it, kept in view while the
// chat scrolls (design 2b). Below desktop the sources open in a sheet.
export function TestBotColumns({ chat, sources }: { chat: ReactNode; sources: ReactNode }) {
  return (
    <div className="flex flex-col gap-4 lg:flex-row lg:items-start">
      <div className="min-w-0 lg:grow-8 lg:basis-130">{chat}</div>
      <div className="hidden min-w-0 lg:sticky lg:top-4 lg:block lg:grow-4 lg:basis-75">{sources}</div>
    </div>
  );
}
