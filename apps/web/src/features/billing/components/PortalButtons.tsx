"use client";

import { LoaderCircle } from "lucide-react";
import { appIcons, Button } from "@/components/ui";
import { useBillingPortal } from "../hooks/use-billing-portal";

type PortalButton = { label: string; isPrimary: boolean };

// Billing's buttons to Polar's portal (design 2g), which opens in the same
// tab and brings the owner back here. Under them, why it couldn't open.
export function PortalButtons({
  buttons,
  openingLabel,
  failedMessage,
}: {
  buttons: readonly PortalButton[];
  openingLabel: string;
  failedMessage: string;
}) {
  const { openingIndex, hasFailed, open } = useBillingPortal();

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-2">
        {buttons.map(({ label, isPrimary }, index) => (
          <Button
            key={label}
            variant={isPrimary ? "primary" : "secondary"}
            disabled={openingIndex !== null}
            onClick={() => open(index)}
            className="w-full sm:w-auto"
          >
            {openingIndex === index ? (
              <>
                <LoaderCircle size={16} aria-hidden className="motion-safe:animate-spin" />
                {openingLabel}
              </>
            ) : (
              <>
                {label}
                <appIcons.external size={16} aria-hidden />
              </>
            )}
          </Button>
        ))}
      </div>
      {hasFailed && (
        <p role="alert" className="flex items-start gap-2 text-label">
          <span aria-hidden className="mt-1.25 size-2 shrink-0 rounded-full bg-danger" />
          {failedMessage}
        </p>
      )}
    </div>
  );
}
