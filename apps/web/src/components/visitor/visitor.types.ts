import type { components } from "@/lib/api/schema";

// What a business's chat page shows its visitors when the API doesn't give it
// the chat (design 2e): an address no business has, a chat that isn't
// available, or a page that couldn't load.
export type VisitorPageState = "notFound" | "unavailable" | "loadError";

// From the API's OpenAPI schema, never described by hand (rules, 7). The
// link's page and answer are the widget's too (plan, 8.3d).
export type VisitorPage = components["schemas"]["LinkOut"];
export type VisitorAnswer = components["schemas"]["LinkAnswerOut"];
export type VisitorLogo = components["schemas"]["LogoOut"];
export type ContactChannel = components["schemas"]["ContactChannelOut"];

// Who asks, as askit.site's server tells the API (ADR 0008): the visitor's IP
// for its limits, and the API's token for this visitor, if there's one.
export type VisitorRequest = { clientIp: string | undefined; visitorToken: string | null };
