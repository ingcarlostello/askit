"use client";

import { useLocale } from "next-intl";
import { useRef, useState } from "react";
import { useRouter } from "@/i18n/navigation";
import { startCheckoutAction } from "../actions/start-checkout.action";
import { AFTER_PAYMENT_PATH } from "../billing.constants";

// The box and "Continue to payment" (design 2g): idle, the box not ticked,
// opening Polar's checkout (kept while the browser leaves for it), or a
// failure to open it.
export type CheckoutFormState = "idle" | "unticked" | "opening" | "failed";

export function useProCheckout() {
  const locale = useLocale();
  const router = useRouter();
  const [consented, setConsented] = useState(false);
  const [state, setState] = useState<CheckoutFormState>("idle");
  const consentRef = useRef<HTMLInputElement>(null);

  function changeConsent(checked: boolean) {
    setConsented(checked);
    if (checked && state === "unticked") setState("idle");
  }

  async function submit() {
    if (!consented) {
      setState("unticked");
      consentRef.current?.focus();
      return;
    }
    setState("opening");
    const result = await startCheckoutAction({ consent: true, locale });
    if (result.ok) {
      window.location.assign(result.value);
      return;
    }
    if (result.error === "subscribed") {
      router.replace(AFTER_PAYMENT_PATH);
      return;
    }
    // Billing closed for this account meanwhile: the page then says it opens soon.
    if (result.error === "notOpen") router.refresh();
    setState("failed");
  }

  return { consented, state, consentRef, changeConsent, submit };
}
