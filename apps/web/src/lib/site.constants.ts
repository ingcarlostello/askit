// Routes and contact details shared by the landing, the waitlist and the
// footer. The legal pages live in src/app/[locale]/(legal) and their texts in
// the "legal" namespace of messages/*.json.
export const LEGAL_PATHS = {
  terms: "/terms",
  privacy: "/privacy",
  dataPolicy: "/data-policy",
  refunds: "/refunds",
} as const;

// Public contact address, also the channel for data requests (Ley 1581). It
// forwards to the owner's inbox; the forwarding is set up in docs/DEPLOYMENT.md.
export const CONTACT_EMAIL = "hola@askit.site";
