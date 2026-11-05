import type { components } from "./schema";

// How the API reports an expected error: a stable code the web translates
// (rules, 15). Shared by the server client and the browser upload.
export type ApiError = components["schemas"]["ErrorDetail"];
type ErrorResponse = components["schemas"]["ErrorResponse"];

export const NETWORK_ERROR: ApiError = { code: "NETWORK_ERROR" };
export const UNEXPECTED_ERROR: ApiError = { code: "UNEXPECTED_ERROR" };

export function isErrorResponse(data: unknown): data is ErrorResponse {
  if (typeof data !== "object" || data === null || !("error" in data)) return false;
  const { error } = data;
  return typeof error === "object" && error !== null && "code" in error && typeof error.code === "string";
}

// The error in a failed response's body, or a generic one.
export function errorFrom(data: unknown): ApiError {
  return isErrorResponse(data) ? data.error : UNEXPECTED_ERROR;
}
