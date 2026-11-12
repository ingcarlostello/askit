import * as Sentry from "@sentry/nextjs";
import { SENTRY_OPTIONS } from "@/lib/monitoring";

// Starts Sentry in the browser, before the app: errors there are reported too
// (rules, 15).
Sentry.init(SENTRY_OPTIONS);
