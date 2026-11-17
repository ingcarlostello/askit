// The visitor's cookie (ADR 0008): the API's visitor token, which only the
// question's server action sets. __Host-: only askit.site sets and reads it.
export const VISITOR_COOKIE = "__Host-askit_vid";

// The same limit as the API's: a visitor token is about 80 characters.
export const VISITOR_TOKEN_MAX_LENGTH = 200;

// A link's address, as the API's businesses.public_slug: lowercase words
// joined by single hyphens, 3 to 40 characters.
export const PUBLIC_SLUG_PATTERN = /^[a-z0-9]+(-[a-z0-9]+)*$/;
export const PUBLIC_SLUG_MIN_LENGTH = 3;
export const PUBLIC_SLUG_MAX_LENGTH = 40;
