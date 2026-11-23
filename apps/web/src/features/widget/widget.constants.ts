// A widget's key, as the API's businesses.public_key (migration 0011): "pk_"
// and 20 hexadecimal characters. Any other path under /embed names no widget.
export const WIDGET_KEY_PATTERN = /^pk_[0-9a-f]{20}$/;

// How long src/proxy.ts waits for the API before a widget's window loads
// (plan, 8.3e): measured from Vercel at about 35 ms warm and 1.2 s with the
// database waking (v112). Past it, the window is refused.
export const WIDGET_LOOKUP_TIMEOUT_MS = 3_000;

// The same limit as the API's: an embed token is about 120 characters.
export const EMBED_TOKEN_MAX_LENGTH = 600;

// The messages between a widget's window and its loader (plan, 8.3f2), marked
// as Askit's, and never with what was asked or answered. The window says it
// loaded, that the visitor closed it, or that a reply arrived, which the
// loader marks while the window is closed; the loader, that it opened the
// window again.
export const WIDGET_MESSAGE_SOURCE = "askit";
export const WINDOW_MESSAGES = ["ready", "close", "unread"] as const;
export const LOADER_MESSAGES = ["open"] as const;

// The logos the API keeps (8.3c): nothing else is served as one.
export const LOGO_CONTENT_TYPES = ["image/png", "image/jpeg", "image/webp"] as const;
// The API's Cache-Control for a logo at its current version, which never
// changes since a new logo gets a new version.
export const LOGO_IMMUTABLE_CACHE = "public, max-age=31536000, immutable";
// How long Vercel's CDN keeps that logo: a day, so a removed logo, or a
// deleted account's, leaves the CDN within one. Browsers keep it a year.
export const LOGO_CDN_CACHE = "max-age=86400";

// A site as the API keeps it in a widget's list: an origin with an ASCII host,
// in lowercase, and a port only for a local one (WIDGET_LOCAL_ORIGINS). It
// goes into a header, so nothing else gets that far.
export const SITE_ORIGIN_PATTERN = /^https?:\/\/[a-z0-9.-]+(:\d{1,5})?$/;
