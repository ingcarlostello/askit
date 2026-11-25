import { DASHBOARD_HOME_PATH } from "@/lib/auth/auth.constants";
import { BILLING_PATH, CHECKOUT_ID_PLACEHOLDER, PRO_PATH, PRO_SETUP_PATH } from "./billing.constants";
import type {
  BillingPlan,
  BillingStatus,
  CheckoutError,
  DashboardEntry,
  ProPage,
  SectionPlan,
  SetupCheck,
} from "./billing.types";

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

// Where Polar's portal brings the owner back: Billing, in the page's language.
export function portalReturnUrl(appUrl: string, locale: string): string {
  return new URL(`/${locale}${BILLING_PATH}`, appUrl).toString();
}

// The plan Billing shows (design 2g). The API decides the access and its
// dates (ADR 0010); this only picks the state to draw. An account with neither
// a plan nor comp has none here: the dashboard sends it elsewhere first.
export function billingPlan(status: BillingStatus): BillingPlan | null {
  if (status.is_comp) return { kind: "comp" };
  const { subscription, access } = status;
  if (subscription === null || access === "pending" || access === "none") return null;
  if (access === "limited" && status.data_kept_until !== null) {
    return {
      kind: "ended",
      endedAt: subscription.ended_at ?? subscription.ends_at,
      dataKeptUntil: status.data_kept_until,
    };
  }
  // A failed renewal in its 7 days of grace, or past them (or unpaid), when
  // the link and the widget stopped.
  if (access === "limited" || subscription.status === "past_due") {
    return {
      kind: "pastDue",
      failedAt: subscription.past_due_at,
      answersUntil: status.grace_ends_at,
      isStopped: access === "limited",
    };
  }
  if (subscription.cancel_at_period_end && subscription.ends_at !== null) {
    return { kind: "ending", worksUntil: subscription.ends_at, dataKeptUntil: status.data_kept_until };
  }
  return { kind: "active", nextChargeAt: subscription.current_period_end };
}

// What each dashboard section shows of the plan (design 2g). The API decides
// the access and its dates (ADR 0010): an open plan with a grace end is a
// failed renewal still answering; a limited one keeps only Billing open.
export function sectionPlan(status: BillingStatus): SectionPlan {
  if (status.access === "limited") return { kind: "locked", dataKeptUntil: status.data_kept_until };
  if (status.access === "open" && status.grace_ends_at !== null) {
    return { kind: "paymentFailed", answersUntil: status.grace_ends_at };
  }
  return { kind: "open" };
}

// Where the demo leads an account (design 2g): one without a dashboard to
// create its assistant (/pro); one with to its state: the dashboard, "Setting
// up your assistant", or Billing for a limited one.
export function dashboardEntry(status: BillingStatus): DashboardEntry {
  if (status.access === "open") return { kind: "dashboard", href: DASHBOARD_HOME_PATH };
  if (status.access === "pending") return { kind: "dashboard", href: PRO_SETUP_PATH };
  if (status.access === "limited") return { kind: "dashboard", href: BILLING_PATH };
  return { kind: "create" };
}

// Whether a sign-up is for Pro (design 2g): src/proxy.ts sends a signed-out
// visitor of /pro to sign up with it as Clerk's redirect_url, absolute or
// not. The sign-up then shows Pro's intro.
export function isProSignUp(redirectUrl: string | undefined, locales: readonly string[]): boolean {
  if (!redirectUrl) return false;
  if (!URL.canParse(redirectUrl, "https://askit.site")) return false;
  const [, locale, ...rest] = new URL(redirectUrl, "https://askit.site").pathname.split("/");
  return locales.includes(locale) && `/${rest.join("/")}` === PRO_PATH;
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
