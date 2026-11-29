import { clerkMiddleware } from "@clerk/nextjs/server";
import { type NextFetchEvent, NextRequest, NextResponse } from "next/server";
import createMiddleware from "next-intl/middleware";
import { PRO_PATH } from "./features/billing/billing.constants";
import { DASHBOARD_PATHS, PAGE_PATH_HEADER } from "./features/dashboard/dashboard.constants";
import { dashboardPathLocale } from "./features/dashboard/dashboard.helpers";
import { linkPagePath } from "./features/link/link.helpers";
import { embedPath, embedRefusal, embedSite, frameAncestors } from "./features/widget/widget.helpers";
import { getWidgetFrame } from "./features/widget/widget.service";
import type { EmbedRefusal } from "./features/widget/widget.types";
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
const withClerk = clerkMiddleware(async (auth, request) => {
  const { pathname } = request.nextUrl;
  const dashboardLocale = dashboardPathLocale(pathname, routing.locales, DASHBOARD_PATHS);
  // /pro and its setup page, like the demo's, ask a signed-out visitor to sign up first.
  const demoLocale = dashboardPathLocale(pathname, routing.locales, [DEMO_PATH, PRO_PATH]);
  if (dashboardLocale === null && demoLocale === null) return handleI18nRouting(request);
  if ((await auth()).userId) {
    return handleI18nRouting(dashboardLocale !== null && isPageLoad(request) ? withPagePath(request) : request);
  }

  if (dashboardLocale !== null) {
    return NextResponse.redirect(new URL(`/${dashboardLocale}${SIGN_IN_PATH}`, request.url));
  }
  const signUp = new URL(`/${demoLocale}${SIGN_UP_PATH}`, request.url);
  signUp.searchParams.set("redirect_url", request.nextUrl.href);
  return NextResponse.redirect(signUp);
});

// Only a window's own load waits for the API (its GET or HEAD, the RSC requests
// included): a server action posts to the page's path and needs no check here.
function isPageLoad(request: NextRequest): boolean {
  return request.method === "GET" || request.method === "HEAD";
}

// A dashboard page's load, with its path and query for the layout, which
// sends a page in another language to the account's (plan, 8.7b). next-intl
// passes the request's headers on. Only for a load: a server action's body
// stays with its own request.
function withPagePath(request: NextRequest): NextRequest {
  const headers = new Headers(request.headers);
  headers.set(PAGE_PATH_HEADER, `${request.nextUrl.pathname}${request.nextUrl.search}`);
  return new NextRequest(request, { headers });
}

function withFrameAncestors(response: NextResponse, site: string | null): NextResponse {
  response.headers.set("Content-Security-Policy", frameAncestors(site));
  return response;
}

function refusedWindow(status: EmbedRefusal): NextResponse {
  return withFrameAncestors(new NextResponse(null, { status }), null);
}

// A widget's window (plan, 8.3; ADR 0009), served before Clerk and next-intl:
// only inside a frame on the site it opened for, when that site is on its
// business's list. Its frame-ancestors names that site alone, so the browser
// checks the page around it. Any refusal, a key the API couldn't check in
// time included, gets its status and 'none', and no page.
async function widgetWindow(request: NextRequest, key: string | null): Promise<NextResponse> {
  if (!isPageLoad(request)) return withFrameAncestors(NextResponse.next(), null);
  if (key === null) return refusedWindow(404);
  const site = embedSite(request.headers.get("sec-fetch-dest"), request.nextUrl.searchParams.get("site"));
  if (site === null) return refusedWindow(403);
  const refusal = embedRefusal(await getWidgetFrame(key), site);
  if (refusal !== null) return refusedWindow(refusal);
  return withFrameAncestors(NextResponse.next(), site);
}

// A business's public link (plan, 8.2) is served before Clerk and next-intl,
// so it sets no cookie and keeps its address as shared: /c/<address> opens
// in the browser's language, and /es/c/… or /en/c/… in the one they name.
// An unknown address keeps its page's 200 and noindex: with Cache Components,
// Next.js sends the page's shell with its own status, whatever the proxy set
// (plan, v113).
export default async function proxy(request: NextRequest, event: NextFetchEvent) {
  const { pathname } = request.nextUrl;
  const embed = embedPath(pathname, routing.locales);
  if (embed !== null) return widgetWindow(request, embed.key);
  const linkPath = linkPagePath(pathname, routing.locales, request.headers.get("accept-language"));
  if (linkPath === null) return withClerk(request, event);
  if (linkPath === pathname) return NextResponse.next();
  const url = request.nextUrl.clone();
  url.pathname = linkPath;
  return NextResponse.rewrite(url);
}

export const config = {
  // Everything except API routes, Next internals, the businesses' logos
  // (8.3f), which next-intl would send to a language, and files with an
  // extension.
  matcher: "/((?!api|_next|_vercel|logos/|.*\\..*).*)",
};
