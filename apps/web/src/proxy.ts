import { clerkMiddleware } from "@clerk/nextjs/server";
import { type NextFetchEvent, type NextRequest, NextResponse } from "next/server";
import createMiddleware from "next-intl/middleware";
import { DASHBOARD_PATHS } from "./features/dashboard/dashboard.constants";
import { dashboardPathLocale } from "./features/dashboard/dashboard.helpers";
import { linkPagePath } from "./features/link/link.helpers";
import { routing } from "./i18n/routing";
import { apiGetAsServer } from "./lib/api/client";
import { SIGN_IN_PATH, SIGN_UP_PATH } from "./lib/auth/auth.constants";
import { env } from "./lib/env";
import { DEMO_PATH } from "./lib/site.constants";

// SPIKE 8.3 (Vercel half), throwaway, never merged: how long the proxy takes
// to look a business up in the API from Vercel, for 8.3e's timeout. The lookup
// is a link address no business has: one read, nothing written or counted.
async function spikeLookup(request: NextRequest): Promise<NextResponse> {
  const slug = request.nextUrl.searchParams.get("slug") ?? "spike-no-such-link";
  const lookupStarted = performance.now();
  const lookup = await apiGetAsServer("/visitor/link/{slug}", { params: { slug }, query: { locale: "es" } });
  const lookupMs = Math.round(performance.now() - lookupStarted);
  const healthStarted = performance.now();
  let health: string;
  try {
    health = String((await fetch(new URL("/health", env.NEXT_PUBLIC_API_URL), { cache: "no-store" })).status);
  } catch {
    health = "unreachable";
  }
  const healthMs = Math.round(performance.now() - healthStarted);
  return NextResponse.json(
    {
      lookup_ms: lookupMs,
      lookup: lookup.ok ? "ok" : lookup.error.code,
      health_ms: healthMs,
      health,
      api: env.NEXT_PUBLIC_API_URL,
      at: new Date().toISOString(),
    },
    { headers: { "Cache-Control": "no-store" } },
  );
}

// Redirects "/" to "/en" (no browser-language detection).
const handleI18nRouting = createMiddleware(routing);

// Clerk makes the session readable with auth(). A signed-out visitor who asks
// for a dashboard page gets an HTTP 307 to the sign-in page here, before
// anything renders: with Cache Components the page itself could only redirect
// after a 200 had been sent (ADR 0005). This is not the protection: the
// dashboard layout and every data read still check the session (ADR 0004).
// The demo is for signed-up visitors: one who isn't gets the sign-up page,
// and comes back to the page they asked for once the account exists.
const withClerk = clerkMiddleware(async (auth, request) => {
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

// A business's public link (plan, 8.2) is served before Clerk and next-intl,
// so it sets no cookie and keeps its address as shared: /c/<address> opens
// in the browser's language, and /es/c/… or /en/c/… in the one they name.
export default function proxy(request: NextRequest, event: NextFetchEvent) {
  const { pathname } = request.nextUrl;
  if (pathname === "/spike-lookup") return spikeLookup(request);
  const linkPath = linkPagePath(pathname, routing.locales, request.headers.get("accept-language"));
  if (linkPath === null) return withClerk(request, event);
  if (linkPath === pathname) return NextResponse.next();
  const url = request.nextUrl.clone();
  url.pathname = linkPath;
  return NextResponse.rewrite(url);
}

export const config = {
  // Everything except API routes, Next internals and files with an extension.
  matcher: "/((?!api|_next|_vercel|.*\\..*).*)",
};
