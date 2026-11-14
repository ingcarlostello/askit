import type { ContactKind } from "./assistant.types";

// What the owner writes, with the API's limits (assistant/constants.py).
export const NAME_MAX_CHARS = 60;
export const GREETING_MAX_CHARS = 300;
export const CONTACT_VALUE_MAX_CHARS = 200;

// The contact channel's kinds in the select's order, after "none" (no channel).
export const CONTACT_KINDS = ["whatsapp", "phone", "email", "url"] as const satisfies readonly ContactKind[];
export const CONTACT_CHOICES = ["none", ...CONTACT_KINDS] as const;

// The keyboard a phone shows for each kind's value.
export const CONTACT_INPUT_TYPES = {
  whatsapp: "tel",
  phone: "tel",
  email: "email",
  url: "url",
} as const satisfies Record<ContactKind, string>;

// A number: "+", then 8 to 15 digits in all (E.164), as the API asks.
export const PHONE_MIN_DIGITS = 8;
export const PHONE_MAX_DIGITS = 15;
