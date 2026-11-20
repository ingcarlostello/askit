// The visitor's cookie (ADR 0008): the API's visitor token, which only a
// question's server action sets, on the link and in the widget. __Host-: only
// askit.site sets and reads it.
export const VISITOR_COOKIE = "__Host-askit_vid";

// The same limit as the API's: a visitor token is about 80 characters.
export const VISITOR_TOKEN_MAX_LENGTH = 200;

// A phone or WhatsApp number's digits, as the API checks them (assistant).
export const PHONE_MIN_DIGITS = 8;
export const PHONE_MAX_DIGITS = 15;
