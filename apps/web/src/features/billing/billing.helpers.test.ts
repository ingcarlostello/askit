import { describe, expect, it } from "vitest";
import { checkoutError, checkoutUrls, proPage, setupOutcome } from "./billing.helpers";
import type { BillingStatus } from "./billing.types";

const STATUS: BillingStatus = {
  access: "none",
  is_comp: false,
  can_subscribe: true,
  subscription: null,
  grace_ends_at: null,
  data_kept_until: null,
};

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
