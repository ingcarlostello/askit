import type { components } from "@/lib/api/schema";

// What a business's chat page shows its visitors when the API doesn't give it
// the chat (design 2e): an address no business has, a chat that isn't
// available, or a page that couldn't load.
export type VisitorPageState = "notFound" | "unavailable" | "loadError";

// A business's logo, from the API's OpenAPI schema (rules, 7).
export type VisitorLogo = components["schemas"]["LogoOut"];
