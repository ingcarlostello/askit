// Routes and contact details shared by the landing, the waitlist and the
// footer. The legal pages live in src/app/[locale]/(legal) and their texts in
// the "legal" namespace of messages/*.json.
export const LEGAL_PATHS = {
  terms: "/terms",
  privacy: "/privacy",
  dataPolicy: "/data-policy",
  refunds: "/refunds",
} as const;

// The demo's businesses (plan, Phase 7), without the locale: the landing's
// call to action, sign-up and src/proxy.ts lead there.
export const DEMO_PATH = "/demo";
// A business's public link, /c/<address> (plan, 8.2): src/proxy.ts serves it
// in the browser's language.
export const LINK_PATH = "/c";
// A link's address, as the API's businesses.public_slug: lowercase words
// joined by single hyphens, 3 to 40 characters. The link's page and the
// dashboard's Widget & link both check it.
export const PUBLIC_SLUG_PATTERN = /^[a-z0-9]+(-[a-z0-9]+)*$/;
export const PUBLIC_SLUG_MIN_LENGTH = 3;
export const PUBLIC_SLUG_MAX_LENGTH = 40;
// A widget's window, /<locale>/embed/<key> (plan, 8.3): only inside a frame on
// a site its business allowed, which src/proxy.ts checks.
export const EMBED_PATH = "/embed";
// The value of the demo's ?from= for an account the dashboard turned away
// (plan, 7g): the businesses' page then says why (design 2c).
export const FROM_DASHBOARD = "dashboard";

// Public contact address, also the channel for data requests (Ley 1581). It
// forwards to the owner's inbox; the forwarding is set up in docs/DEPLOYMENT.md.
export const CONTACT_EMAIL = "hola@askit.site";
