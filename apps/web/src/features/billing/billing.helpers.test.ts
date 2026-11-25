import { describe, expect, it } from "vitest";
import {
  billingPlan,
  checkoutError,
  checkoutUrls,
  dashboardEntry,
  isProSignUp,
  portalReturnUrl,
  proPage,
  sectionPlan,
  setupOutcome,
} from "./billing.helpers";
import type { BillingStatus } from "./billing.types";

const STATUS: BillingStatus = {
  access: "none",
  is_comp: false,
  can_subscribe: true,
  subscription: null,
  grace_ends_at: null,
  data_kept_until: null,
};

type Subscription = NonNullable<BillingStatus["subscription"]>;

const SUBSCRIPTION: Subscription = {
  status: "active",
  current_period_end: "2026-12-23T10:00:00Z",
  cancel_at_period_end: false,
  ends_at: null,
  past_due_at: null,
  ended_at: null,
};

function subscribed(subscription: Partial<Subscription>, status: Partial<BillingStatus> = {}): BillingStatus {
  return { ...STATUS, access: "open", subscription: { ...SUBSCRIPTION, ...subscription }, ...status };
}

describe("billingPlan", () => {
  it("shows an active plan with its next charge", () => {
    expect(billingPlan(subscribed({}))).toEqual({ kind: "active", nextChargeAt: "2026-12-23T10:00:00Z" });
  });

  it("shows a canceled plan until its end, with until when its data will be kept", () => {
    const canceling = subscribed(
      { cancel_at_period_end: true, ends_at: "2026-12-23T10:00:00Z" },
      { data_kept_until: "2027-01-22T10:00:00Z" },
    );

    expect(billingPlan(canceling)).toEqual({
      kind: "ending",
      worksUntil: "2026-12-23T10:00:00Z",
      dataKeptUntil: "2027-01-22T10:00:00Z",
    });
  });

  it("shows a failed renewal in its grace, with until when the link and the widget answer", () => {
    const pastDue = subscribed(
      { status: "past_due", past_due_at: "2026-12-23T10:00:00Z" },
      { grace_ends_at: "2026-12-30T10:00:00Z" },
    );

    expect(billingPlan(pastDue)).toEqual({
      kind: "pastDue",
      failedAt: "2026-12-23T10:00:00Z",
      answersUntil: "2026-12-30T10:00:00Z",
      isStopped: false,
    });
  });

  it("shows a failed renewal past its grace, or unpaid, as stopped", () => {
    const pastGrace = subscribed(
      { status: "past_due", past_due_at: "2026-12-23T10:00:00Z" },
      { access: "limited", grace_ends_at: "2026-12-30T10:00:00Z" },
    );
    const unpaid = subscribed({ status: "unpaid" }, { access: "limited" });

    expect(billingPlan(pastGrace)).toMatchObject({ kind: "pastDue", isStopped: true });
    expect(billingPlan(unpaid)).toEqual({ kind: "pastDue", failedAt: null, answersUntil: null, isStopped: true });
  });

  it("shows an ended plan with until when its data is kept, its end from Polar's or the scheduled one", () => {
    const ended = { access: "limited" as const, data_kept_until: "2027-01-29T10:00:00Z" };

    expect(billingPlan(subscribed({ status: "canceled", ended_at: "2026-12-30T10:00:00Z" }, ended))).toEqual({
      kind: "ended",
      endedAt: "2026-12-30T10:00:00Z",
      dataKeptUntil: "2027-01-29T10:00:00Z",
    });
    expect(billingPlan(subscribed({ cancel_at_period_end: true, ends_at: "2026-12-30T10:00:00Z" }, ended))).toMatchObject(
      { kind: "ended", endedAt: "2026-12-30T10:00:00Z" },
    );
  });

  it("shows Pro included for a comp account, whatever its subscription says", () => {
    expect(billingPlan({ ...STATUS, access: "open", is_comp: true })).toEqual({ kind: "comp" });
    expect(billingPlan(subscribed({ status: "canceled" }, { is_comp: true }))).toEqual({ kind: "comp" });
  });

  it("has no plan for an account the dashboard sends elsewhere", () => {
    expect(billingPlan(STATUS)).toBeNull();
    expect(billingPlan(subscribed({ status: "incomplete" }, { access: "pending" }))).toBeNull();
  });
});

describe("sectionPlan", () => {
  it("leaves a section as it is while the plan is open, comp included", () => {
    expect(sectionPlan(subscribed({}))).toEqual({ kind: "open" });
    expect(sectionPlan({ ...STATUS, access: "open", is_comp: true })).toEqual({ kind: "open" });
  });

  it("puts the payment-failed notice above it during the grace", () => {
    const pastDue = subscribed({ status: "past_due" }, { grace_ends_at: "2026-12-30T10:00:00Z" });

    expect(sectionPlan(pastDue)).toEqual({ kind: "paymentFailed", answersUntil: "2026-12-30T10:00:00Z" });
  });

  it("locks it once only Billing is open, with the date an ended plan's data is kept until", () => {
    const ended = subscribed({ status: "canceled" }, { access: "limited", data_kept_until: "2027-01-29T10:00:00Z" });
    const unpaid = subscribed({ status: "unpaid" }, { access: "limited" });

    expect(sectionPlan(ended)).toEqual({ kind: "locked", dataKeptUntil: "2027-01-29T10:00:00Z" });
    expect(sectionPlan(unpaid)).toEqual({ kind: "locked", dataKeptUntil: null });
  });
});

describe("dashboardEntry", () => {
  it("offers an account without a dashboard to create its assistant", () => {
    expect(dashboardEntry(STATUS)).toEqual({ kind: "create" });
  });

  it("takes an account with one to its state: the dashboard, setup or Billing", () => {
    expect(dashboardEntry({ ...STATUS, access: "open" })).toEqual({ kind: "dashboard", href: "/documents" });
    expect(dashboardEntry({ ...STATUS, access: "pending" })).toEqual({ kind: "dashboard", href: "/pro/setup" });
    expect(dashboardEntry({ ...STATUS, access: "limited" })).toEqual({ kind: "dashboard", href: "/billing" });
  });
});

describe("isProSignUp", () => {
  it.each(["https://askit.site/es/pro", "http://localhost:3000/en/pro", "/es/pro"])(
    "is a sign-up for Pro when Clerk brings the account back to /pro: %s",
    (redirectUrl) => {
      expect(isProSignUp(redirectUrl, ["en", "es"])).toBe(true);
    },
  );

  it.each([undefined, "", "https://askit.site/es/demo", "https://askit.site/es/pro/setup", "https://askit.site/fr/pro", "/pro"])(
    "isn't one for anything else: %s",
    (redirectUrl) => {
      expect(isProSignUp(redirectUrl, ["en", "es"])).toBe(false);
    },
  );
});

describe("portalReturnUrl", () => {
  it("brings the owner back to Billing in the page's language", () => {
    expect(portalReturnUrl("https://askit.site", "es")).toBe("https://askit.site/es/billing");
  });
});

describe("proPage", () => {
  it("offers Pro to an account that never paid, once billing is open for it", () => {
    expect(proPage(STATUS)).toEqual({ kind: "buy" });
  });

  it("says Pro opens soon while billing isn't open for the account", () => {
    expect(proPage({ ...STATUS, can_subscribe: false })).toEqual({ kind: "soon" });
  });

  it("sends an account with the dashboard there", () => {
    expect(proPage({ ...STATUS, access: "open" })).toEqual({ kind: "dashboard" });
  });

  it("offers Pro again after a checkout left unpaid, which keeps the account pending for an hour", () => {
    expect(proPage({ ...STATUS, access: "pending" })).toEqual({ kind: "buy" });
  });

  it("reactivates an ended plan while its data is kept", () => {
    const ended = { ...STATUS, access: "limited" as const, data_kept_until: "2027-01-29T10:00:00Z" };

    expect(proPage(ended)).toEqual({ kind: "reactivate", dataKeptUntil: "2027-01-29T10:00:00Z" });
  });

  it("sends a failed renewal past its grace to the dashboard, to pay in Polar's portal", () => {
    expect(proPage({ ...STATUS, access: "limited" })).toEqual({ kind: "dashboard" });
  });
});

describe("checkoutUrls", () => {
  it("brings the buyer back to setup with Polar's checkout id, or to /pro", () => {
    expect(checkoutUrls("https://askit.site", "es")).toEqual({
      successUrl: "https://askit.site/es/pro/setup?checkout_id={CHECKOUT_ID}",
      returnUrl: "https://askit.site/es/pro",
    });
  });
});

describe("checkoutError", () => {
  it("tells billing not open and an account already subscribed from any other failure", () => {
    expect(["BILLING_NOT_OPEN", "SUBSCRIPTION_ACTIVE", "NETWORK_ERROR"].map(checkoutError)).toEqual([
      "notOpen",
      "subscribed",
      "failed",
    ]);
  });
});

describe("setupOutcome", () => {
  it("opens the dashboard once the subscription is in", () => {
    expect(setupOutcome({ payment: "paid", access: "open" })).toBe("open");
  });

  it("says the payment wasn't completed for a checkout that ended unpaid", () => {
    expect(setupOutcome({ payment: "not_paid", access: "none" })).toBe("notPaid");
  });

  it("keeps waiting while the payment or its copy is on its way", () => {
    expect(setupOutcome({ payment: "processing", access: "pending" })).toBe("waiting");
    expect(setupOutcome({ payment: "paid", access: "pending" })).toBe("waiting");
  });
});
