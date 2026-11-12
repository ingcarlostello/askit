import * as Sentry from "@sentry/nextjs";
import { SENTRY_OPTIONS } from "@/lib/monitoring";

// Starts Sentry on the server, where Next reports the errors of Server
// Components, server actions and the proxy (rules, 15).
export function register() {
  Sentry.init(SENTRY_OPTIONS);
}

export const onRequestError = Sentry.captureRequestError;
