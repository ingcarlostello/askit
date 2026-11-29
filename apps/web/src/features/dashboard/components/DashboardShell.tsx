import { UserButton } from "@clerk/nextjs";
import { type ReactNode, Suspense } from "react";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { TimeZoneSync } from "@/components/TimeZoneSync";
import { ProBadge } from "@/features/billing/components/ProBadge";
import { BellLink, UsageBell } from "@/features/usage/components/UsageBell";
import { Link } from "@/i18n/navigation";
import { DASHBOARD_HOME_PATH } from "@/lib/auth/auth.constants";
import { BottomBar } from "./BottomBar";
import { BusinessChip } from "./BusinessChip";
import { SectionTabs } from "./SectionTabs";
import { ToolsMenu } from "./ToolsMenu";
import { ToolsRail } from "./ToolsRail";

// The Pro dashboard's frame (plan, Phase 2; design 2a). Sections: top tabs on
// desktop and tablet (their own row on tablet), the bottom bar on mobile.
// Tools: the side rail on desktop, the side menu on tablet and mobile. On the
// right, Usage's bell, the Pro badge, the business and the account menu
// (designs 2d, 2g and 2i).
// In the limited dashboard every section and tool but Billing and Account
// shows a lock.
export function DashboardShell({ isLimited, children }: { isLimited: boolean; children: ReactNode }) {
  return (
    <div className="flex flex-1 flex-col">
      <header className="flex flex-wrap items-center gap-x-6 gap-y-3 px-4 py-3 sm:px-6 sm:py-3.5 lg:px-8">
        <div className="flex items-center gap-1 lg:contents">
          <ToolsMenu isLimited={isLimited} className="-ml-2.5 lg:hidden" />
          <Link href={DASHBOARD_HOME_PATH} className="shrink-0 rounded-full">
            <AskitLogo title="Askit" className="h-7 sm:h-8" />
          </Link>
        </div>
        <SectionTabs
          isLimited={isLimited}
          className="order-3 hidden basis-full sm:block lg:order-none lg:grow lg:basis-105"
        />
        {/* Below desktop it takes the row's free space, so a long name is cut instead of wrapping. */}
        <div className="ml-auto flex min-w-0 flex-1 items-center justify-end gap-2 sm:gap-3 lg:flex-none">
          {/* Usage's bell, only while the dashboard is open (design 2i). */}
          {!isLimited && (
            <Suspense fallback={<BellLink level={null} />}>
              <UsageBell />
            </Suspense>
          )}
          <ProBadge />
          <BusinessChip />
          {/* The account menu (profile, sign out); its 44px box keeps the header steady while Clerk loads. */}
          <div className="grid size-11 shrink-0 place-items-center">
            <UserButton />
          </div>
        </div>
      </header>
      <div className="flex flex-1 gap-6 px-4 pt-2 pb-3 sm:px-6 sm:pb-10 lg:px-8 lg:pt-3 lg:pb-12">
        <ToolsRail isLimited={isLimited} className="hidden lg:flex" />
        <main className="min-w-0 flex-1">{children}</main>
      </div>
      <BottomBar isLimited={isLimited} className="sm:hidden" />
      <TimeZoneSync />
    </div>
  );
}
