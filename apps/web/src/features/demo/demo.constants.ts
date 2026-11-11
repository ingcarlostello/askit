// The demo businesses the web has texts for (messages/*.json, demo.businesses).
// Which of them is a demo in each environment is the API's mark (plan, Phase 7):
// another business is its texts here and its mark there (Phase 9).
export const DEMO_BUSINESS_SLUGS = ["la-terraza"] as const;

// How many of a business's suggested questions its card on the businesses'
// page offers (design 2c); its chat shows them all.
export const SUGGESTIONS_ON_CARD = 3;

// With this many questions left or fewer, the counter warns with an amber dot (design 2c).
export const LOW_QUESTIONS_LEFT = 3;

// An answer takes a search and a model call, with one retry if the model's
// reply is invalid: far longer than the API client's usual 10 seconds.
export const ANSWER_TIMEOUT_MS = 60_000;
