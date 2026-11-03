import { File } from "lucide-react";
import { useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { cx } from "@/lib/cx";
import { SectionHeading } from "./SectionHeading";

function Question({ dark, children }: { dark: boolean; children: ReactNode }) {
  return (
    <div
      className={cx(
        "max-w-[80%] self-end rounded-[16px_16px_4px_16px] px-4 py-3 text-body",
        dark ? "bg-card text-fg" : "bg-control",
      )}
    >
      {children}
    </div>
  );
}

function Answer({ tone, children }: { tone: "invented" | "sourced" | "refusal"; children: ReactNode }) {
  return (
    <div
      className={cx(
        "max-w-[88%] self-start rounded-[4px_16px_16px_16px] px-4 py-3 text-body",
        tone === "invented" && "border border-l-3 border-inset border-l-danger bg-card",
        tone === "sourced" && "bg-inverse-raised",
        tone === "refusal" && "border-l-3 border-warning bg-inverse-raised",
      )}
    >
      {children}
    </div>
  );
}

function Flag({ children }: { children: ReactNode }) {
  return (
    <span className="flex items-center gap-1.5 self-start text-label">
      <span aria-hidden className="size-2 rounded-full bg-danger" />
      {children}
    </span>
  );
}

export function Comparison() {
  const t = useTranslations("landing.compare");

  return (
    <section aria-labelledby="compare-title" className="flex flex-col gap-9 pb-24">
      <div className="reveal">
        <SectionHeading id="compare-title" eyebrow={t("eyebrow")} title={t("title")} />
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="reveal flex min-w-0 flex-col gap-3.5 rounded-xl bg-card p-6">
          <div className="flex items-center justify-between gap-3">
            <h3 className="text-card-title">{t("generic")}</h3>
            <span className="inline-flex h-7 items-center rounded-full bg-control px-3 text-caption">{t("fromMemory")}</span>
          </div>
          <Question dark={false}>{t("priceQuestion")}</Question>
          <Answer tone="invented">{t("priceInvented")}</Answer>
          <Flag>{t("priceInventedNote")}</Flag>
          <Question dark={false}>{t("offTopicQuestion")}</Question>
          <Answer tone="invented">{t("offTopicAnswered")}</Answer>
          <Flag>{t("offTopicAnsweredNote")}</Flag>
        </div>
        <div className="reveal flex min-w-0 flex-col gap-3.5 rounded-xl bg-inverse p-6 text-on-inverse">
          <div className="flex items-center justify-between gap-3">
            <h3 className="text-card-title">Askit</h3>
            <span className="inline-flex h-7 items-center rounded-full bg-lime px-3 text-caption text-black">
              {t("fromFiles")}
            </span>
          </div>
          <Question dark>{t("priceQuestion")}</Question>
          <Answer tone="sourced">{t("priceSourced")}</Answer>
          <span className="inline-flex h-7.5 items-center gap-1.5 self-start rounded-md bg-inverse-raised px-3 text-caption">
            <File size={13} aria-hidden />
            {t("source")}
          </span>
          <Question dark>{t("offTopicQuestion")}</Question>
          <Answer tone="refusal">{t("offTopicRefused")}</Answer>
        </div>
      </div>
      <p className="text-center text-label text-fg-muted">{t("caption")}</p>
    </section>
  );
}
