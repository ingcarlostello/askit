// The widget's sites, checked as the API checks them (plan, 8.3a2), so the
// card refuses before saving.

// At most this many per widget.
export const MAX_SITES = 20;
// What the owner may type for one site: a domain or a whole address.
export const SITE_INPUT_MAX_LENGTH = 300;
// A DNS name's longest form.
export const HOST_MAX_LENGTH = 253;
// A DNS label: letters, digits and inner hyphens, at most 63 characters.
export const DNS_LABEL_PATTERN = /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/;
// The hosts a widget may also show on in development only, with the API's
// WIDGET_LOCAL_ORIGINS.
export const LOCAL_HOSTS: ReadonlySet<string> = new Set(["localhost", "127.0.0.1"]);
// Second levels under a country's domain, as in laterraza.com.co: a domain
// there has three labels, and its twin with "www" is offered too.
export const COUNTRY_SECOND_LEVELS: ReadonlySet<string> = new Set(["ac", "co", "com", "edu", "gob", "gov", "net", "org"]);

// The colors one tap away (design 2f), as the API keeps them, each with its
// name under widgetLink.look.presets.
export const COLOR_PRESETS = [
  { value: "#c7f33c", name: "lime" },
  { value: "#262626", name: "black" },
  { value: "#9a3412", name: "terracotta" },
  { value: "#1d4ed8", name: "blue" },
  { value: "#047857", name: "green" },
] as const;

// The preview's suggested questions: the model may write Askit's first, as in
// Test my bot.
export const SUGGESTIONS_TIMEOUT_MS = 30_000;

// The logo, as the API takes it (plan, 8.3c): PNG, JPEG or WebP by its
// extension, up to 256 KB.
export const LOGO_MAX_BYTES = 256 * 1024;
export const LOGO_EXTENSIONS = [".png", ".jpg", ".jpeg", ".webp"] as const;
// What the file picker offers.
export const LOGO_ACCEPT = [...LOGO_EXTENSIONS, "image/png", "image/jpeg", "image/webp"].join(",");
