"use client";

import { useState } from "react";
import { openPortalAction } from "../actions/open-portal.action";

// Billing's buttons to Polar's portal (design 2g): the one opening it, kept
// while the browser leaves for the portal, and whether it couldn't open.
export function useBillingPortal() {
  const [openingIndex, setOpeningIndex] = useState<number | null>(null);
  const [hasFailed, setHasFailed] = useState(false);

  async function open(index: number) {
    setOpeningIndex(index);
    setHasFailed(false);
    const result = await openPortalAction();
    if (result.ok) {
      window.location.assign(result.value);
      return;
    }
    setOpeningIndex(null);
    setHasFailed(true);
  }

  return { openingIndex, hasFailed, open };
}
