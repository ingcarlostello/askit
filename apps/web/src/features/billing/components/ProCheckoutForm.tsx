"use client";

import { ArrowRight, LoaderCircle } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { Button } from "@/components/ui";
import { LEGAL_UPDATED_AT } from "@/features/legal/legal.constants";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { LEGAL_PATHS } from "@/lib/site.constants";
import { PROCESSING_AGREEMENT_PATH } from "../billing.constants";
import { useProCheckout } from "../hooks/use-pro-checkout";

// The legal texts open apart, so the box keeps its state.
function LegalLink({ href, children }: { href: string; children: ReactNode }) {
  return (
    <Link href={href} target="_blank" rel="noopener" prefetch={false} className="underline underline-offset-2">
      {children}
    </Link>
  );
}

// The box for the Pro terms, the data policy and the processing agreement,
// with their date, and "Continue to payment" to Polar's checkout (design 2g).
export function ProCheckoutForm() {
  const t = useTranslations("pro");
  const format = useFormatter();
  const { consented, state, consentRef, changeConsent, submit } = useProCheckout();
  const isOpening = state === "opening";
  const isUnticked = state === "unticked";
  // The date the API stores with the consent (DATA_POLICY_VERSION).
  const date = format.dateTime(new Date(LEGAL_UPDATED_AT.dataPolicy), { dateStyle: "long", timeZone: "UTC" });

  return (
    <div className="flex flex-col gap-3">
      <label className="flex min-h-11 cursor-pointer items-start gap-3 text-body-sm">
        <input
          ref={consentRef}
          type="checkbox"
          checked={consented}
          onChange={(event) => changeConsent(event.target.checked)}
          aria-invalid={isUnticked || undefined}
          aria-describedby={isUnticked ? "pro-consent-error" : undefined}
          className={cx(
            "mt-0.5 size-5 shrink-0 cursor-pointer rounded accent-inverse",
            isUnticked && "outline-2 outline-offset-2 outline-danger",
          )}
        />
        <span>
          {t.rich("consent", {
            date,
            terms: (chunks) => <LegalLink href={LEGAL_PATHS.terms}>{chunks}</LegalLink>,
            policy: (chunks) => <LegalLink href={LEGAL_PATHS.dataPolicy}>{chunks}</LegalLink>,
            agreement: (chunks) => <LegalLink href={PROCESSING_AGREEMENT_PATH}>{chunks}</LegalLink>,
          })}
        </span>
      </label>
      {isUnticked && (
        <p id="pro-consent-error" className="ml-8 flex items-start gap-2 text-label">
          <span aria-hidden className="mt-1.25 size-2 shrink-0 rounded-full bg-danger" />
          {t("consentError")}
        </p>
      )}
      <Button size="lg" disabled={isOpening} onClick={submit} className="w-full">
        {isOpening ? (
          <>
            <LoaderCircle size={18} aria-hidden className="motion-safe:animate-spin" />
            {t("opening")}
          </>
        ) : (
          <>
            {t("cta")}
            <ArrowRight size={18} aria-hidden />
          </>
        )}
      </Button>
      {state === "failed" && (
        <p role="alert" className="flex items-start gap-2 text-label">
          <span aria-hidden className="mt-1.25 size-2 shrink-0 rounded-full bg-danger" />
          {t("openFailed")}
        </p>
      )}
      <p className="text-caption text-fg-muted">{t("polarNote")}</p>
    </div>
  );
}
