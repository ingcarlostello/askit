import { CHECKOUT_ID_PLACEHOLDER, PRO_PATH, PRO_SETUP_PATH } from "./billing.constants";
import type { BillingStatus, CheckoutError, ProPage, SetupCheck } from "./billing.types";

// What /pro does for an account, from its billing status (design 2g). One
// that has the dashboard goes there, an ended plan reactivates while its data
// is kept, and until billing opens for it, "Pro opens soon". A checkout left
// unpaid keeps the account pending for an hour (ADR 0010), and Polar's back
// button brings the buyer here: the page offers Pro again, as the API allows.
export function proPage(status: BillingStatus): ProPage {
  if (status.access === "open") return { kind: "dashboard" };
  // A failed renewal past its grace pays in Polar's portal, from Billing.
  if (status.access === "limited" && status.data_kept_until === null) return { kind: "dashboard" };
  if (!status.can_subscribe) return { kind: "soon" };
  if (status.data_kept_until !== null) return { kind: "reactivate", dataKeptUntil: status.data_kept_until };
  return { kind: "buy" };
}

// Where Polar sends the buyer: "Setting up your assistant", with Polar's
// placeholder for the checkout's id, once paid; /pro from its back button.
export function checkoutUrls(appUrl: string, locale: string): { successUrl: string; returnUrl: string } {
  const page = (path: string) => new URL(`/${locale}${path}`, appUrl).toString();
  return {
    successUrl: `${page(PRO_SETUP_PATH)}?checkout_id=${CHECKOUT_ID_PLACEHOLDER}`,
    returnUrl: page(PRO_PATH),
  };
}

// The API's refusal of a checkout, as /pro tells it.
export function checkoutError(code: string): CheckoutError {
  if (code === "BILLING_NOT_OPEN") return "notOpen";
  if (code === "SUBSCRIPTION_ACTIVE") return "subscribed";
  return "failed";
}

// Where a check of the setup leaves the account: its dashboard once the
// subscription is in, "not completed" for a checkout that ended unpaid, and
// still waiting otherwise.
export function setupOutcome(check: SetupCheck): "open" | "notPaid" | "waiting" {
  if (check.access === "open") return "open";
  return check.payment === "not_paid" ? "notPaid" : "waiting";
}
