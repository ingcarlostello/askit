import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type LinkPage = components["schemas"]["LinkOut"];
export type LinkAnswer = components["schemas"]["LinkAnswerOut"];
export type LinkLocale = components["schemas"]["Locale"];
export type ContactChannel = components["schemas"]["ContactChannelOut"];
