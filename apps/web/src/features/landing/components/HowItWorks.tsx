import { useTranslations } from "next-intl";
import { ValueTag } from "@/components/ui/ValueTag";
import { SECTION_IDS } from "../landing.constants";
import { SectionHeading } from "./SectionHeading";

export function HowItWorks() {
  const t = useTranslations("landing.how");
  const chip = "inline-flex h-7.5 items-center rounded-full bg-control px-3 text-caption";

  const steps = [
    {
      key: "upload",
      footer: (
        <>
          <span className={chip}>menu.pdf</span>
          <span className={chip}>{t("upload.file2")}</span>
          <span className={chip}>{t("upload.file3")}</span>
        </>
      ),
    },
    {
      key: "test",
      footer: (
        <>
          <span aria-hidden className="h-7 w-3/5 rounded-md bg-hatch" />
          <ValueTag>{t("test.bestMatch")}</ValueTag>
        </>
      ),
    },
    {
      key: "share",
      footer: (
        <code className="w-full overflow-x-auto rounded-md bg-control px-3 py-2.5 font-mono text-caption whitespace-nowrap">
          {t("share.link")}
        </code>
      ),
    },
  ] as const;

  return (
    <section id={SECTION_IDS.how} aria-labelledby="how-title" className="flex scroll-mt-4 flex-col gap-9 pb-24">
      <div className="reveal">
        <SectionHeading id="how-title" eyebrow={t("eyebrow")} title={t("title")} />
      </div>
      <ol className="grid gap-4 lg:grid-cols-3">
        {steps.map((step, i) => (
          <li key={step.key} className="reveal flex min-w-0 flex-col gap-3.5 rounded-xl bg-card p-6">
            <span aria-hidden className="text-display text-neutral tabular-nums">
              {String(i + 1).padStart(2, "0")}
            </span>
            <h3 className="text-card-title">{t(`${step.key}.title`)}</h3>
            <p className="text-body text-fg-muted">{t(`${step.key}.text`)}</p>
            <div className="mt-auto flex flex-wrap items-center gap-1.5 pt-2">{step.footer}</div>
          </li>
        ))}
      </ol>
    </section>
  );
}
