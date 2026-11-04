import type { components } from "@/lib/api/schema";
import type { STATUS_FILTERS } from "./documents.constants";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type DocumentItem = components["schemas"]["DocumentOut"];
export type DocumentList = components["schemas"]["DocumentListOut"];
export type DocumentStatus = components["schemas"]["DocumentStatus"];
export type DocumentErrorCode = components["schemas"]["DocumentErrorCode"];

export type StatusFilter = (typeof STATUS_FILTERS)[number];
