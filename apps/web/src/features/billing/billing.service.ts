import "server-only";
import { cache } from "react";
import { apiGet, apiPostAsOwner, apiPostAsVisitor, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import { env } from "@/lib/env";
import type { Result } from "@/lib/result.types";
import { checkoutError, checkoutUrls, portalReturnUrl } from "./billing.helpers";
import type { CheckSetupInput, StartCheckoutInput } from "./billing.schemas";
import type { BillingStatus, CheckoutError, SetupCheck } from "./billing.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The signed-in account's plan and access, read once per request. The API
// keeps the account's email and, the first time, the page's language once it
// has access (plan, 8.4b).
export const getBillingStatus = cache(async (locale: string): Promise<Result<BillingStatus, ApiError>> => {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/billing/status", token, { query: { locale: locale === "es" ? "es" : "en" } });
});

// Polar's hosted checkout for the signed-in account (design 2g). The API
// records the consent and ties the checkout to the Clerk id; the buyer's IP
// goes along so Polar sets the tax country from it, and is never stored.
export async function startCheckout(
  input: StartCheckoutInput,
  clientIp: string | undefined,
): Promise<Result<string, CheckoutError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "failed" };
  const { successUrl, returnUrl } = checkoutUrls(env.NEXT_PUBLIC_APP_URL, input.locale);
  const result = await apiPostAsVisitor(
    "/billing/checkout",
    { consent: input.consent, locale: input.locale, success_url: successUrl, return_url: returnUrl },
    token,
    { clientIp },
  );
  if (result.ok) return { ok: true, value: result.value.url };
  return { ok: false, error: checkoutError(result.error.code) };
}

// Polar's portal for the signed-in account's subscription (design 2g): the
// card, the receipts, canceling and keeping the plan, back to Billing.
export async function openPortal(locale: string): Promise<Result<string, "failed">> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "failed" };
  const result = await apiPostAsOwner(
    "/billing/portal",
    { return_url: portalReturnUrl(env.NEXT_PUBLIC_APP_URL, locale) },
    token,
  );
  return result.ok ? { ok: true, value: result.value.url } : { ok: false, error: "failed" };
}

// Whether the payment came through: the checkout Polar sent the buyer back
// from is confirmed (the API copies its subscription if the webhook is late);
// without one, the account's access says.
export async function checkSetup(input: CheckSetupInput, locale: string): Promise<Result<SetupCheck, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  if (input.checkoutId !== null) {
    return apiPostAsOwner("/billing/checkout/confirm", { checkout_id: input.checkoutId }, token);
  }
  const status = await getBillingStatus(locale);
  if (!status.ok) return status;
  // No checkout to ask about: only access says whether one came through.
  const payment = status.value.access === "pending" ? "processing" : "not_paid";
  return { ok: true, value: { payment, access: status.value.access } };
}
