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
