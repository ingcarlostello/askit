// Sections of each document, in reading order. Each key has a title and a
// body under legal.<document>.sections.<key> in messages/*.json, and doubles
// as the section's anchor.
export const LEGAL_SECTIONS = {
  terms: [
    "operator",
    "service",
    "stage",
    "accounts",
    "demo",
    "plan",
    "content",
    "answers",
    "acceptableUse",
    "privacy",
    "availability",
    "liability",
    "suspension",
    "changes",
    "law",
    "contact",
  ],
  // "chats" is what the link's notice points to (plan, 8.2).
  privacy: ["who", "collect", "chats", "use", "share", "cookies", "retention", "rights", "minors", "changes"],
  dataPolicy: [
    "controller",
    "scope",
    "data",
    "authorization",
    "purposes",
    "processors",
    "retention",
    "rights",
    "requests",
    "procedure",
    "security",
    "minors",
    "changes",
    "validity",
  ],
  refunds: ["free", "cancel", "currentPeriod", "exceptions", "request", "processing"],
} as const;

export type LegalDocumentId = keyof typeof LEGAL_SECTIONS;

// Date each legal document was last updated (months are 0-based in Date.UTC).
// Formatted with next-intl on each page, never by hand. Each document keeps
// its own date because the data policy's is the version people accept on the
// waitlist: it must match DATA_POLICY_VERSION in the API's core/legal.py.
export const LEGAL_UPDATED_AT = {
  terms: Date.UTC(2026, 10, 12),
  privacy: Date.UTC(2026, 10, 23),
  dataPolicy: Date.UTC(2026, 10, 23),
  refunds: Date.UTC(2026, 10, 3),
} as const satisfies Record<LegalDocumentId, number>;

export const SIC_URL = "https://www.sic.gov.co";
export const POLAR_URL = "https://polar.sh";
