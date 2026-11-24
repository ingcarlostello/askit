import type { components } from "@/lib/api/schema";

export type BillingStatus = components["schemas"]["BillingStatusOut"];
export type Access = BillingStatus["access"];
export type SetupCheck = components["schemas"]["CheckoutConfirmOut"];

// What /pro shows, or the dashboard instead (design 2g).
export type ProPage =
  | { kind: "buy" }
  | { kind: "reactivate"; dataKeptUntil: string }
  | { kind: "soon" }
  | { kind: "dashboard" };

// Why "Continue to payment" didn't open Polar's checkout.
export type CheckoutError = "notOpen" | "subscribed" | "failed";

// What "Setting up your assistant" shows.
export type SetupState = "waiting" | "slow" | "notPaid";
