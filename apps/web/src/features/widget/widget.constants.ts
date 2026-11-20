// A widget's key, as the API's businesses.public_key (migration 0011): "pk_"
// and 20 hexadecimal characters. Any other path under /embed names no widget.
export const WIDGET_KEY_PATTERN = /^pk_[0-9a-f]{20}$/;

// How long src/proxy.ts waits for the API before a widget's window loads
// (plan, 8.3e): measured from Vercel at about 35 ms warm and 1.2 s with the
// database waking (v112). Past it, the window is refused.
export const WIDGET_LOOKUP_TIMEOUT_MS = 3_000;

// A site as the API keeps it in a widget's list: an origin with an ASCII host,
// in lowercase, and a port only for a local one (WIDGET_LOCAL_ORIGINS). It
// goes into a header, so nothing else gets that far.
export const SITE_ORIGIN_PATTERN = /^https?:\/\/[a-z0-9.-]+(:\d{1,5})?$/;
