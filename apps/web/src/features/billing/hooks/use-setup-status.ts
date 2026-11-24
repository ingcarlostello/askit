"use client";

import { useEffect, useState } from "react";
import { useRouter } from "@/i18n/navigation";
import { checkSetupAction } from "../actions/check-setup.action";
import {
  AFTER_PAYMENT_PATH,
  SETUP_GIVE_UP_AFTER_MS,
  SETUP_POLL_MS,
  SETUP_SLOW_AFTER_MS,
} from "../billing.constants";
import { setupOutcome } from "../billing.helpers";
import type { SetupState } from "../billing.types";

// "Setting up your assistant" (design 2g). The subscription's copy arrives
// by Polar's webhook, which a page can only wait for by asking: an effect,
// since nothing on the server can push it (rules, 3). It asks every few
// seconds, opens Documents once the account has access, says it's taking
// longer after a while, and stops at "not completed" or after 10 minutes.
// "Check again" starts it over.
export function useSetupStatus(checkoutId: string | null) {
  const router = useRouter();
  const [state, setState] = useState<SetupState>("waiting");
  const [round, setRound] = useState(0);

  useEffect(() => {
    let isActive = true;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const startedAt = Date.now();

    async function check() {
      const result = await checkSetupAction({ checkoutId });
      if (!isActive) return;
      const outcome = result.ok ? setupOutcome(result.value) : "waiting";
      if (outcome === "open") {
        router.replace(AFTER_PAYMENT_PATH);
        return;
      }
      if (outcome === "notPaid") {
        setState("notPaid");
        return;
      }
      const elapsed = Date.now() - startedAt;
      if (elapsed >= SETUP_SLOW_AFTER_MS) setState("slow");
      if (elapsed < SETUP_GIVE_UP_AFTER_MS) timer = setTimeout(check, SETUP_POLL_MS);
    }

    void check();
    return () => {
      isActive = false;
      clearTimeout(timer);
    };
  }, [checkoutId, router, round]);

  return { state, checkAgain: () => setRound((value) => value + 1) };
}
