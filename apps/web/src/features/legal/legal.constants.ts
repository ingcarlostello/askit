// Date the four legal documents were last updated (2026-11-03; months are
// 0-based in Date.UTC). Formatted with next-intl on each page, never by hand.
export const LEGAL_UPDATED_AT = Date.UTC(2026, 10, 3);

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
  privacy: ["who", "collect", "use", "share", "cookies", "retention", "rights", "minors", "changes"],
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

export const SIC_URL = "https://www.sic.gov.co";
export const POLAR_URL = "https://polar.sh";
