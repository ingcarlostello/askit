"use client";

import { CircleX, Clock, LoaderCircle, RefreshCw } from "lucide-react";
import { useTranslations } from "next-intl";
import { Button, buttonStyles } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { CONTACT_EMAIL, DEMO_PATH } from "@/lib/site.constants";
import { PRO_PATH } from "../billing.constants";
import { useSetupStatus } from "../hooks/use-setup-status";

// "Setting up your assistant" after Polar's checkout (design 2g): waiting,
// taking longer, or the payment not completed.
export function SetupStatus({ checkoutId }: { checkoutId: string | null }) {
  const t = useTranslations("pro.setup");
  const tPro = useTranslations("pro");
  const { state, checkAgain } = useSetupStatus(checkoutId);
  const copy = {
    waiting: { title: t("waitTitle"), body: t("waitBody") },
    slow: { title: t("slowTitle"), body: t("slowBody") },
    notPaid: { title: t("failTitle"), body: t("failBody") },
  }[state];

  return (
    <div className="flex justify-center py-6 sm:py-14 lg:py-18">
      <section className="flex w-full max-w-130 flex-col items-center gap-4 rounded-xl bg-card px-5 py-8 text-center shadow-card sm:px-8 sm:py-10">
        {state === "waiting" ? (
          <LoaderCircle size={48} strokeWidth={1.5} aria-hidden className="motion-safe:animate-spin" />
        ) : (
          <span aria-hidden className="grid size-14 place-items-center rounded-full bg-control">
            {state === "slow" ? <Clock size={24} /> : <CircleX size={24} />}
          </span>
        )}
        <div role="status" aria-live="polite" className="flex flex-col gap-2">
          <h1 className="text-title font-light sm:text-heading">{copy.title}</h1>
          <p className="max-w-100 text-body text-fg-muted">{copy.body}</p>
        </div>
        {state === "slow" && (
          <>
            <Button variant="secondary" icon={RefreshCw} onClick={checkAgain}>
              {t("checkAgain")}
            </Button>
            <p className="max-w-95 text-label text-fg-muted">{t("slowHelp", { email: CONTACT_EMAIL })}</p>
          </>
        )}
        {state === "notPaid" && (
          <div className="flex flex-wrap justify-center gap-2">
            <Link href={PRO_PATH} className={buttonStyles()}>
              {t("tryAgain")}
            </Link>
            <Link href={DEMO_PATH} className={buttonStyles({ variant: "secondary" })}>
              {tPro("backDemo")}
            </Link>
          </div>
        )}
      </section>
    </div>
  );
}
