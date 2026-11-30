import { UserButton } from "@clerk/nextjs";
import { getTranslations } from "next-intl/server";
import { Suspense, type ReactNode } from "react";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { LocaleSwitcherKeepingQuery } from "@/components/LocaleSwitcher";
import { LocaleSwitchGuard } from "@/components/LocaleSwitchGuard";
import { ThemeToggle } from "@/components/theme/ThemeToggle";
import { TimeZoneSync } from "@/components/TimeZoneSync";
import { Skeleton } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { DemoEntryButton } from "./DemoEntryButton";

// The demo's frame (design 2c): the logo, back to the landing; the way to
// Pro or to the account's dashboard (2g), the language, the theme and the
// account; and the page, at most 1240px wide. A new language clears the chat
// on the page, so the switcher warns first while it has answers.
export async function DemoShell({ children }: { children: ReactNode }) {
  const t = await getTranslations("demo.languageWarning");

  return (
    <LocaleSwitchGuard
      warning={{
        title: t("title"),
        description: t("detail"),
        confirmLabel: t("confirm"),
        cancelLabel: t("cancel"),
      }}
    >
      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between gap-3 px-4 py-3 sm:px-6 sm:py-3.5 lg:px-8">
          <Link href="/" className="shrink-0 rounded-full">
            <AskitLogo title="Askit" className="h-7 sm:h-8" />
          </Link>
          <div className="flex items-center gap-2">
            {/* It reads the account's plan; the rest of the header doesn't wait for it. */}
            <Suspense fallback={null}>
              <DemoEntryButton />
            </Suspense>
            {/* It reads the URL too; the placeholder keeps its size. */}
            <Suspense fallback={<Skeleton className="h-12 w-27" />}>
              <LocaleSwitcherKeepingQuery />
            </Suspense>
            {/* From tablet up: on a phone the header is full. The choice made on
                the landing or at sign-in still applies. */}
            <span className="hidden sm:flex">
              <ThemeToggle />
            </span>
            {/* The account menu (profile, sign out); its 44px box keeps the header steady while Clerk loads. */}
            <div className="grid size-11 place-items-center">
              <UserButton />
            </div>
          </div>
        </header>
        <main className="flex-1 px-4 pt-1 pb-6 sm:px-6 sm:pt-2 sm:pb-10 lg:px-8 lg:pt-3 lg:pb-12">
          <div className="mx-auto flex w-full max-w-310 flex-col gap-4 sm:gap-6">{children}</div>
        </main>
        <TimeZoneSync />
      </div>
    </LocaleSwitchGuard>
  );
}
