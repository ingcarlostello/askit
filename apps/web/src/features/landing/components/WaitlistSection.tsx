import { ArrowUpRight } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { buttonStyles } from "@/components/ui/Button";
import { WaitlistForm } from "@/features/waitlist/components/WaitlistForm";
import type { EntryMode } from "../landing.helpers";
import { SECTION_IDS } from "../landing.constants";
import { ctaHref } from "../landing.helpers";

// The one lime card on the page: the waitlist before launch, the demo after.
export function WaitlistSection({ mode }: { mode: EntryMode }) {
  const t = useTranslations("landing.closing");
  const locale = useLocale();

  return (
    <section id={SECTION_IDS.waitlist} aria-labelledby="closing-title" className="scroll-mt-4 pb-16">
      <div className="reveal flex flex-col items-center gap-5 rounded-2xl bg-lime px-4.5 py-10 text-center text-black sm:px-6 sm:py-14">
        <h2 id="closing-title" className="max-w-180 text-section font-normal text-balance">
          {t(`${mode}.title`)}
        </h2>
        <p className="max-w-135 text-[17px] leading-[26px]">{t(`${mode}.text`)}</p>
        {mode === "waitlist" ? (
          <WaitlistForm />
        ) : (
          <a href={ctaHref("live", locale)} className={buttonStyles({ ink: true, size: "lg" })}>
            {t("live.cta")}
            <ArrowUpRight size={16} aria-hidden />
          </a>
        )}
      </div>
    </section>
  );
}
