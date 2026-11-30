import type { DemoBusinessSlug } from "./demo.types";

// The demo businesses the web has texts for (messages/*.json, demo.businesses),
// in the order of their cards. Which of them is a demo in each environment is
// the API's mark (plan, Phase 7): another business is its texts here, its color
// below and its mark there (Phase 9).
export const DEMO_BUSINESS_SLUGS = ["la-terraza", "bolt-and-byte", "logistica-express"] as const;

// Each demo business's avatar color (design 2k), a token in globals.css: whole
// class names, so Tailwind finds them.
export const DEMO_BUSINESS_COLORS = {
  "la-terraza": "bg-demo-la-terraza",
  "bolt-and-byte": "bg-demo-bolt-and-byte",
  "logistica-express": "bg-demo-logistica-express",
} as const satisfies Record<DemoBusinessSlug, string>;

// How many of a business's suggested questions its card on the businesses'
// page offers (design 2c); its chat shows them all.
export const SUGGESTIONS_ON_CARD = 3;
