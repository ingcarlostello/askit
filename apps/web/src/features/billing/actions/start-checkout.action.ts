"use server";

import { headers } from "next/headers";
import type { Result } from "@/lib/result.types";
import { getClientIp } from "@/utils/client-ip.utils";
import { startCheckoutSchema } from "../billing.schemas";
import { startCheckout } from "../billing.service";
import type { CheckoutError } from "../billing.types";

// "Continue to payment" (design 2g): the URL of Polar's checkout for the
// signed-in account. The consent comes from the browser, so it is checked
// here; the API checks the session, who may buy and the return addresses.
export async function startCheckoutAction(input: unknown): Promise<Result<string, CheckoutError>> {
  const parsed = startCheckoutSchema.safeParse(input);
  if (!parsed.success) return { ok: false, error: "failed" };
  return startCheckout(parsed.data, getClientIp(await headers()));
}
