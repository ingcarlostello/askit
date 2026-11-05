import { clerkMiddleware } from "@clerk/nextjs/server";
import { NextResponse } from "next/server";
import createMiddleware from "next-intl/middleware";
import { DASHBOARD_PATHS } from "./features/dashboard/dashboard.constants";
import { dashboardPathLocale } from "./features/dashboard/dashboard.helpers";
import { routing } from "./i18n/routing";
import { SIGN_IN_PATH } from "./lib/auth/auth.constants";

// Redirects "/" to "/en" (no browser-language detection).
const handleI18nRouting = createMiddleware(routing);

// Clerk makes the session readable with auth(). A signed-out visitor who asks
// for a dashboard page gets an HTTP 307 to the sign-in page here, before
// anything renders: with Cache Components the page itself could only redirect
// after a 200 had been sent (ADR 0005). This is not the protection: the
// dashboard layout and every data read still check the session (ADR 0004).
export default clerkMiddleware(async (auth, request) => {
  const locale = dashboardPathLocale(request.nextUrl.pathname, routing.locales, DASHBOARD_PATHS);
  if (locale !== null && !(await auth()).userId) {
    return NextResponse.redirect(new URL(`/${locale}${SIGN_IN_PATH}`, request.url));
  }
  return handleI18nRouting(request);
});

export const config = {
  // Everything except API routes, Next internals and files with an extension.
  matcher: "/((?!api|_next|_vercel|.*\\..*).*)",
};
