import type { Breadcrumb, ErrorEvent } from "@sentry/nextjs";

// What an event keeps of its request and breadcrumbs: where the error
// happened, never what was sent (rules, 15 and 16).
const KEPT_REQUEST_FIELDS = ["method", "url"] as const;
const KEPT_BREADCRUMB_DATA = ["method", "url", "from", "to", "status_code"] as const;

// Whether an error page's error came from the server: Next gives those a
// digest and has already reported them there (instrumentation.ts).
export function isFromServer(error: unknown): boolean {
  return error instanceof Error && "digest" in error && typeof error.digest === "string";
}

function withoutQuery(url: string): string {
  return url.split("?", 1)[0];
}

// The last filter before an event leaves, whatever an integration added: the
// request's method and address without its query (the demo's ?q= is a
// question), and no user. The settings already collect none of it. Like the
// API, it never sends an exception's message: a hydration error, say, quotes
// the page's text, and in the dashboard that can be a question. Something
// thrown that isn't an Error brings its text in the event's message instead.
export function scrubEvent(event: ErrorEvent): ErrorEvent {
  for (const exception of event.exception?.values ?? []) {
    exception.value = "";
  }
  delete event.message;
  delete event.logentry;
  const { request } = event;
  if (request) {
    const kept: ErrorEvent["request"] = {};
    for (const field of KEPT_REQUEST_FIELDS) {
      if (request[field] !== undefined) kept[field] = request[field];
    }
    if (kept.url) kept.url = withoutQuery(kept.url);
    event.request = kept;
  }
  delete event.user;
  delete event.extra;
  return event;
}

// Console breadcrumbs can quote anything the page logged, and clicks and typing
// (ui.*) quote the element's label, which can hold a file's name: they are
// dropped. The rest keep their kind and addresses, without queries.
export function scrubBreadcrumb(breadcrumb: Breadcrumb): Breadcrumb | null {
  if (breadcrumb.category === "console" || breadcrumb.category?.startsWith("ui.")) return null;
  const { data } = breadcrumb;
  if (!data) return breadcrumb;
  const kept: Record<string, unknown> = {};
  for (const key of KEPT_BREADCRUMB_DATA) {
    const value: unknown = data[key];
    if (value !== undefined) kept[key] = typeof value === "string" ? withoutQuery(value) : value;
  }
  return { ...breadcrumb, data: kept };
}
