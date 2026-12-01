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
import { HeaderPreferences } from "./HeaderPreferences";
import { SectionTabs } from "./SectionTabs";
import { SidebarToggle } from "./SidebarToggle";
import { ToolsMenu } from "./ToolsMenu";
import { ToolsRail } from "./ToolsRail";
import { ToolsSidebarProvider } from "./ToolsSidebarProvider";

// The Pro dashboard's frame (plan, Phase 2; design 2a). Sections: top tabs from
// tablet up (their own row below 1440 px, plan v194), the bottom bar on mobile.
// Tools: on desktop, the side bar of icons, which the header's toggle widens in
// place to show their names (plan, v194); on tablet and mobile, the side menu
// behind the hamburger. On
// the right, the language and theme switchers from tablet up (v194), Usage's
// bell, the Pro badge, the business and the account menu (designs 2d, 2g and
// 2i).
// In the limited dashboard every section and tool but Billing and Account
// shows a lock.
export function DashboardShell({ isLimited, children }: { isLimited: boolean; children: ReactNode }) {
  return (
    <ToolsSidebarProvider>
      <div className="flex flex-1 flex-col">
        <header className="flex flex-wrap items-center gap-x-6 gap-y-3 px-4 py-3 sm:px-6 sm:py-3.5 lg:px-8">
          <div className="flex shrink-0 items-center gap-1">
            <ToolsMenu isLimited={isLimited} className="-ml-2.5 lg:hidden" />
            {/* On desktop, centered over the side bar it widens. */}
            <SidebarToggle className="hidden lg:grid" />
            <Link href={DASHBOARD_HOME_PATH} className="shrink-0 rounded-full">
              <AskitLogo title="Askit" className="h-7 sm:h-8" />
            </Link>
          </div>
          {/* On their own row until 1440 px, where they fit in the header's in Spanish; there they never shrink. */}
          <SectionTabs
            isLimited={isLimited}
            className="order-3 hidden basis-full sm:block 2xl:order-none 2xl:shrink-0 2xl:basis-auto"
          />
          {/* It takes the row's free space, so a long name is cut instead of wrapping. */}
          <div className="ml-auto flex min-w-0 flex-1 items-center justify-end gap-2 sm:gap-3">
            {/* On a phone they're in the side menu instead. */}
            <HeaderPreferences className="hidden sm:flex" />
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
    </ToolsSidebarProvider>
  );
}
