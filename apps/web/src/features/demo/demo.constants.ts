import type { DemoBusinessSlug } from "./demo.types";

// The demo businesses the web has texts for (messages/*.json, demo.businesses),
// in the order of their cards. Which of them is a demo in each environment is
// the API's mark (plan, Phase 7): another business is its texts here, its color
// below and its mark there (Phase 9).
export const DEMO_BUSINESS_SLUGS = ["la-terraza", "bolt-and-byte", "logistica-express"] as const;

// Each demo business's logo (public/demo): a white mark on a circle in its
// color from design 2k, the --color-demo-* values in globals.css.
export const DEMO_BUSINESS_LOGOS = {
  "la-terraza": "/demo/la-terraza.svg",
  "bolt-and-byte": "/demo/bolt-and-byte.svg",
  "logistica-express": "/demo/logistica-express.svg",
} as const satisfies Record<DemoBusinessSlug, string>;

// How many of a business's suggested questions its card on the businesses'
// page offers (design 2c); its chat shows them all.
export const SUGGESTIONS_ON_CARD = 3;
