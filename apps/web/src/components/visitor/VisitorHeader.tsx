import Image from "next/image";
import { Suspense, type ReactNode } from "react";
import { LocaleSwitcherKeepingQuery } from "@/components/LocaleSwitcher";
import { Skeleton } from "@/components/ui";
import { cx } from "@/lib/cx";
import { initialsOf } from "@/utils/initials.utils";
import { logoPath } from "./visitor.helpers";
import type { VisitorLogo } from "./visitor.types";

type VisitorHeaderProps = {
  // The business, on its chat; none on a page that isn't one (design 2e).
  business?: string;
  // Its logo, in place of its initials (designs 2e and 2f).
  logo?: VisitorLogo | null;
  // On a phone, the chat's "New chat" (design 2e); in a widget's window, its
  // close button (2f).
  action?: ReactNode;
  // In a widget's window, it stays in view as the chat scrolls.
  className?: string;
};

// The header of a business's chat for its visitors, on its link (design 2e)
// and in its widget's window (2f): the business's logo or initials and its
// name, the language, and on a phone the chat's own button.
export function VisitorHeader({ business, logo, action, className }: VisitorHeaderProps) {
  return (
    <header
      className={cx(
        "flex items-center gap-2 border-b border-separator px-4 py-2.5 sm:gap-3 sm:border-0 sm:px-0 sm:py-3.5",
        className,
      )}
    >
      <div className="flex min-w-0 flex-1 items-center gap-2.5">
        {business && (
          <>
            {logo ? (
              // Next to the name, which says who it is: decoration. askit.site
              // serves it as is (unoptimized): it comes from the API at its size.
              <Image
                src={logoPath(logo)}
                alt=""
                width={44}
                height={44}
                unoptimized
                className="size-9 shrink-0 rounded-full bg-control object-cover sm:size-11"
              />
            ) : (
              <span
                aria-hidden
                className="grid size-9 shrink-0 place-items-center rounded-full bg-control text-label font-medium sm:size-11 sm:bg-card"
              >
                {initialsOf(business)}
              </span>
            )}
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
