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

// What Billing shows of the plan (design 2g), with the dates each state names.
// A null date is one Polar didn't send.
export type BillingPlan =
  | { kind: "active"; nextChargeAt: string }
  | { kind: "ending"; worksUntil: string; dataKeptUntil: string | null }
  | { kind: "pastDue"; failedAt: string | null; answersUntil: string | null; isStopped: boolean }
  | { kind: "ended"; endedAt: string | null; dataKeptUntil: string }
  | { kind: "comp" };

// What a dashboard section shows of the plan (design 2g): the section as it
// is, the payment-failed notice above it during the grace, or the locked card
// once only Billing is open. A locked plan without a date stopped paying.
export type SectionPlan =
  | { kind: "open" }
  | { kind: "paymentFailed"; answersUntil: string }
  | { kind: "locked"; dataKeptUntil: string | null };

// Where the demo leads an account (design 2g): to create its assistant, or to
// its dashboard in the state it's in.
export type DashboardEntry = { kind: "create" } | { kind: "dashboard"; href: string };

// Why "Continue to payment" didn't open Polar's checkout.
export type CheckoutError = "notOpen" | "subscribed" | "failed";

// What "Setting up your assistant" shows.
export type SetupState = "waiting" | "slow" | "notPaid";
