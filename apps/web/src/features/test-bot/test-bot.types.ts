import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7). The
// chat's own types are shared with the demo (components/chat).
export type TestAnswer = components["schemas"]["TestAnswerOut"];
export type CallUsage = components["schemas"]["CallUsageOut"];
