import "server-only";
import { auth } from "@clerk/nextjs/server";
import { redirect } from "@/i18n/navigation";
import { SIGN_IN_PATH } from "./auth.constants";

// The signed-in person's Clerk id. Anyone else is sent to the sign-in page in
// their language. Clerk treats a session with pending tasks as signed out.
export async function requireSignedIn(locale: string): Promise<string> {
  const { userId } = await auth();
  if (!userId) {
    return redirect({ href: SIGN_IN_PATH, locale });
  }
  return userId;
}

// The dashboard's owner: for now anyone signed in, until the dashboard has its
// own gate (plan, 7g).
export async function requireOwner(locale: string): Promise<string> {
  return requireSignedIn(locale);
}

// The owner's Clerk session token, which the API verifies on each request
// (sub-phase 4a). Null when signed out. Read per request, never cached.
export async function getSessionToken(): Promise<string | null> {
  const { getToken } = await auth();
  return getToken();
}
