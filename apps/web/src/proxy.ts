import { clerkMiddleware } from "@clerk/nextjs/server";
import createMiddleware from "next-intl/middleware";
import { routing } from "./i18n/routing";

// Redirects "/" to "/en" (no browser-language detection).
const handleI18nRouting = createMiddleware(routing);

// Clerk makes the session readable with auth(); it protects nothing here.
// Each dashboard page checks the session itself (src/lib/auth/session.ts).
export default clerkMiddleware((_auth, request) => handleI18nRouting(request));

export const config = {
  // Everything except API routes, Next internals and files with an extension.
  matcher: "/((?!api|_next|_vercel|.*\\..*).*)",
};
