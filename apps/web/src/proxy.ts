import { clerkMiddleware } from "@clerk/nextjs/server";
import { NextResponse } from "next/server";
import createMiddleware from "next-intl/middleware";
import { DASHBOARD_PATHS } from "./features/dashboard/dashboard.constants";
import { dashboardPathLocale } from "./features/dashboard/dashboard.helpers";
import { routing } from "./i18n/routing";
import { SIGN_IN_PATH, SIGN_UP_PATH } from "./lib/auth/auth.constants";
import { DEMO_PATH } from "./lib/site.constants";

// Redirects "/" to "/en" (no browser-language detection).
const handleI18nRouting = createMiddleware(routing);

// Clerk makes the session readable with auth(). A signed-out visitor who asks
// for a dashboard page gets an HTTP 307 to the sign-in page here, before
// anything renders: with Cache Components the page itself could only redirect
// after a 200 had been sent (ADR 0005). This is not the protection: the
// dashboard layout and every data read still check the session (ADR 0004).
// The demo is for signed-up visitors: one who isn't gets the sign-up page,
// and comes back to the page they asked for once the account exists.
export default clerkMiddleware(async (auth, request) => {
  const { pathname } = request.nextUrl;
  const dashboardLocale = dashboardPathLocale(pathname, routing.locales, DASHBOARD_PATHS);
  const demoLocale = dashboardPathLocale(pathname, routing.locales, [DEMO_PATH]);
  if (dashboardLocale === null && demoLocale === null) return handleI18nRouting(request);
  if ((await auth()).userId) return handleI18nRouting(request);

  if (dashboardLocale !== null) {
    return NextResponse.redirect(new URL(`/${dashboardLocale}${SIGN_IN_PATH}`, request.url));
  }
  const signUp = new URL(`/${demoLocale}${SIGN_UP_PATH}`, request.url);
  signUp.searchParams.set("redirect_url", request.nextUrl.href);
  return NextResponse.redirect(signUp);
});

export const config = {
  // Everything except API routes, Next internals and files with an extension.
  matcher: "/((?!api|_next|_vercel|.*\\..*).*)",
};
