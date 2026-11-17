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
// The value of the demo's ?from= for an account the dashboard turned away
// (plan, 7g): the businesses' page then says why (design 2c).
export const FROM_DASHBOARD = "dashboard";

// Public contact address, also the channel for data requests (Ley 1581). It
// forwards to the owner's inbox; the forwarding is set up in docs/DEPLOYMENT.md.
export const CONTACT_EMAIL = "hola@askit.site";
