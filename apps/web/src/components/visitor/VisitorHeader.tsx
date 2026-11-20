import { Suspense, type ReactNode } from "react";
import { LocaleSwitcherKeepingQuery } from "@/components/LocaleSwitcher";
import { Skeleton } from "@/components/ui";
import { initialsOf } from "@/utils/initials.utils";

type VisitorHeaderProps = {
  // The business, on its chat; none on a page that isn't one (design 2e).
  business?: string;
  // On a phone, the chat's "New chat" (design 2e).
  action?: ReactNode;
};

// The header of a business's chat for its visitors, on its link (design 2e)
// and in its widget's window (2f): the business's initials and name, the
// language, and on a phone the chat's own button. Askit's tokens until 8.3
// brings each business's logo and color.
export function VisitorHeader({ business, action }: VisitorHeaderProps) {
  return (
    <header className="flex items-center gap-2 border-b border-separator px-4 py-2.5 sm:gap-3 sm:border-0 sm:px-0 sm:py-3.5">
      <div className="flex min-w-0 flex-1 items-center gap-2.5">
        {business && (
          <>
            <span
              aria-hidden
              className="grid size-9 shrink-0 place-items-center rounded-full bg-control text-label font-medium sm:size-11 sm:bg-card"
            >
              {initialsOf(business)}
            </span>
            <p className="truncate font-medium sm:text-card-title sm:font-normal">{business}</p>
          </>
        )}
      </div>
      {/* It reads the URL too; the placeholder keeps its size. */}
      <Suspense fallback={<Skeleton className="h-12 w-27" />}>
        <LocaleSwitcherKeepingQuery />
      </Suspense>
      {action}
    </header>
  );
}
