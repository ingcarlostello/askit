// Paths without the locale (plan, 8.4). /pro and /pro/setup live under the
// demo's layout: signed in, like the demo, and src/proxy.ts sends a signed-out
// visitor to sign up first.
export const PRO_PATH = "/pro";
export const PRO_SETUP_PATH = "/pro/setup";
// Billing (8.4f), which "Reactivate" leads back to.
export const BILLING_PATH = "/billing";
// Where a new owner lands once paid (design 2g): Documents, whose empty state
// guides the first upload.
export const AFTER_PAYMENT_PATH = "/documents";
// The processing agreement's page, which 8.4g writes.
export const PROCESSING_AGREEMENT_PATH = "/data-processing-agreement";

// Polar replaces it with the checkout's id in the success URL.
export const CHECKOUT_ID_PLACEHOLDER = "{CHECKOUT_ID}";
// Polar adds it to the success URL: a customer session's token, which the
// setup page takes off the address at once and never keeps (8.4c).
export const POLAR_SESSION_PARAM = "customer_session_token";

// "Setting up your assistant" (design 2g): it asks every 3 seconds, says it's
// taking longer after 20, and stops asking after 10 minutes, when its help
// line sends the owner to write to us.
export const SETUP_POLL_MS = 3_000;
export const SETUP_SLOW_AFTER_MS = 20_000;
export const SETUP_GIVE_UP_AFTER_MS = 10 * 60_000;
