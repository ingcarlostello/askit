import { ArrowUpRight, Bell } from "lucide-react";
import { useFormatter, useLocale, useTranslations } from "next-intl";
import type { CSSProperties } from "react";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { buttonStyles } from "@/components/ui/Button";
import { ValueTag } from "@/components/ui/ValueTag";
import { cx } from "@/lib/cx";
import type { EntryMode } from "../landing.helpers";
import { PRO_PLAN } from "@/lib/plan.constants";
import { SAMPLE_STATS, SECTION_IDS } from "../landing.constants";
import { ctaHref } from "../landing.helpers";

// Staggered entrance for the hero, one step every 120 ms.
function delay(step: number): CSSProperties {
  return { animationDelay: `${step * 120}ms` };
}

export function Hero({ mode }: { mode: EntryMode }) {
  const t = useTranslations("landing.hero");
  const locale = useLocale();

  return (
    <section aria-labelledby="hero-title" className="flex flex-col items-center gap-5.5 pt-10 text-center sm:pt-14">
      <span
        style={delay(0)}
        className="inline-flex h-8 items-center gap-2 rounded-full bg-card px-3.5 text-label motion-safe:animate-rise"
      >
        <span aria-hidden className="size-2 rounded-full bg-lime ring-3 ring-lime-pale" />
        {t(`badge.${mode}`)}
      </span>
      <h1 id="hero-title" style={delay(1)} className="text-hero text-balance motion-safe:animate-rise">
        {t("title")}
      </h1>
      <p style={delay(2)} className="max-w-155 text-name font-normal text-fg-muted motion-safe:animate-rise sm:text-[18px] sm:leading-7">
        {t("lead")}
      </p>
      <div style={delay(3)} className="mt-1 flex flex-wrap justify-center gap-2.5 motion-safe:animate-rise">
        <a href={ctaHref(mode, locale)} className={buttonStyles({ ink: true, size: "lg" })}>
          {t(`cta.${mode}`)}
          <ArrowUpRight size={16} aria-hidden />
        </a>
        <a href={`#${SECTION_IDS.how}`} className={buttonStyles({ variant: "secondary", on: "inset", size: "lg" })}>
          {t("how")}
        </a>
      </div>
      <HeroVisual />
      <p className="text-label text-fg-muted">{t("sampleNote")}</p>
    </section>
  );
}

function HeroVisual() {
  const t = useTranslations("landing.hero");

  return (
    <div
      aria-label={t("visualLabel")}
      role="group"
      className="mx-auto mt-10 flex max-w-275 flex-wrap items-start justify-center gap-4 sm:mt-14 lg:gap-0"
    >
      <div style={delay(6)} className="z-10 w-full max-w-85 motion-safe:animate-rise lg:mt-66 lg:-mr-11 lg:w-68">
        <div className="motion-safe:animate-float">
          <TopicsCard />
        </div>
      </div>
      <div style={delay(4)} className="order-first w-full lg:order-none lg:w-auto motion-safe:animate-rise">
        <PhoneMockup />
      </div>
      <div style={delay(8)} className="z-10 w-full max-w-85 motion-safe:animate-rise lg:mt-75 lg:-ml-11 lg:w-71">
        <div className="motion-safe:animate-float [animation-delay:-3.5s]">
          <SourcesCard />
        </div>
      </div>
    </div>
  );
}

const glassCard =
  "rounded-xl border border-glass-edge bg-glass text-left shadow-float backdrop-blur-[18px]";

function TopicsCard() {
  const t = useTranslations("landing.hero");
  const format = useFormatter();
  const topics = ["menu", "bookings", "hours", "allergies"] as const;
  const miniBars = [40, 60, 45, 75, 55, 85, 100];

  return (
    <div className={cx(glassCard, "flex flex-col gap-3.5 p-4")}>
      <span className="text-label">{t("topicsTitle")}</span>
      <div className="flex justify-between gap-3">
        <ul className="flex flex-col gap-2 text-caption text-fg-muted">
          {topics.map((topic, i) => (
            <li key={topic} className={cx("flex items-center gap-1.5", i === 0 && "text-fg")}>
              <span aria-hidden className={cx("size-1.5 rounded-full", i === 0 ? "bg-fg" : "bg-dot-off")} />
              {t(`topics.${topic}`)}
            </li>
          ))}
        </ul>
        <div className="flex flex-col items-end gap-1.5">
          <ValueTag>{format.number(SAMPLE_STATS.topTopicShare / 100, { style: "percent" })}</ValueTag>
          <span className="mt-2 text-caption text-fg-muted">{t("topics.menu")}</span>
          <span className="text-heading font-light tabular-nums">{format.number(SAMPLE_STATS.topTopicCount)}</span>
        </div>
      </div>
      <div aria-hidden className="flex h-6.5 items-end gap-0.75">
        {miniBars.map((height, i) => (
          <span
            key={i}
            style={{ height: `${height}%` }}
            className={cx(
              "flex-1 rounded-sm",
              i === miniBars.length - 1 ? "bg-lime" : i === miniBars.length - 2 ? "bg-hatch" : "bg-inset",
            )}
          />
        ))}
      </div>
    </div>
  );
}

function SourcesCard() {
  const t = useTranslations("landing.hero");
  const formats = ["PDF", "DOC", "XLS"];

  return (
    <div className={cx(glassCard, "flex flex-col gap-3 p-4.5")}>
      <span className="text-name">{t("sourceCard.title")}</span>
      <span className="text-caption text-fg-muted">{t("sourceCard.text")}</span>
      <div className="flex items-end justify-between gap-3">
        <div className="flex flex-col gap-0.5">
          <span className="text-micro font-normal text-fg-muted">{t("sourceCard.docs")}</span>
          <span className="text-title font-light tabular-nums">{SAMPLE_STATS.documentsInUse}</span>
        </div>
        <div aria-hidden className="flex">
          {formats.map((label, i) => (
            <span
              key={label}
              className={cx(
                "-ml-2.5 grid size-9 place-items-center rounded-full border-2 border-control text-[9px] font-medium first:ml-0",
                ["bg-white text-black", "bg-inset", "bg-lime-pale text-black"][i],
              )}
            >
              {label}
            </span>
          ))}
          <span className="-ml-2.5 grid size-9 place-items-center rounded-full border-2 border-control bg-inverse text-[9px] font-medium text-on-inverse">
            +{PRO_PLAN.fileFormats - formats.length}
          </span>
        </div>
      </div>
    </div>
  );
}

function PhoneMockup() {
  const t = useTranslations("landing.hero");
  const format = useFormatter();
  const { answeredWithSource, questionsThisMonth } = SAMPLE_STATS;
  const share = format.number(answeredWithSource / questionsThisMonth, { style: "percent" });

  return (
    <div className="flex justify-center [mask-image:linear-gradient(180deg,black_72%,transparent_100%)]">
      <div
        role="img"
        aria-label={t("phoneAlt", { count: answeredWithSource })}
        className="relative h-155 w-75 rounded-device bg-device p-2.5 shadow-device"
      >
        <span aria-hidden className="absolute top-32.5 -left-0.75 h-11 w-0.75 rounded-sm bg-device" />
        <span aria-hidden className="absolute top-42.5 -right-0.75 h-17.5 w-0.75 rounded-sm bg-device" />
        <div className="relative flex h-full flex-col gap-3.5 overflow-hidden rounded-device-screen bg-canvas px-4.5 pt-13.5 pb-4.5 text-left">
          <span aria-hidden className="absolute top-3 left-1/2 h-6.5 w-23 -translate-x-1/2 rounded-full bg-black" />
          <div className="flex items-center justify-between">
            <AskitLogo variant="symbol" className="h-6.5" />
            <span className="grid size-8 place-items-center rounded-full bg-card">
              <Bell size={15} aria-hidden />
            </span>
          </div>
          <div className="flex flex-col text-[26px] leading-[30px] font-light tracking-[-0.02em]">
            <span>{t("phone.hello")}</span>
            <span className="text-neutral">{t("phone.sub")}</span>
          </div>
          <div className="flex flex-col gap-0.5">
            <span className="flex items-center gap-1.5 text-caption text-fg-muted">
              <span aria-hidden className="size-1.5 rounded-full bg-fg" />
              {t("phone.kpiLabel")}
            </span>
            <span className="text-kpi-hero tabular-nums">
              {format.number(answeredWithSource)}
              <span className="ml-1 text-[0.32em] tracking-normal">{t("phone.unit")}</span>
            </span>
          </div>
          <div className="flex flex-col items-center gap-2 rounded-xl bg-card p-3.5">
            <div className="relative size-42.5">
              <svg width="170" height="170" viewBox="0 0 170 170" aria-hidden>
                <circle cx="85" cy="85" r="66" fill="none" strokeWidth="14" className="stroke-inset" />
                <circle
                  cx="85"
                  cy="85"
                  r="66"
                  fill="none"
                  strokeWidth="14"
                  strokeLinecap="round"
                  strokeDasharray={`${Math.round((answeredWithSource / questionsThisMonth) * 415)} 415`}
                  transform="rotate(-90 85 85)"
                  className="stroke-lime motion-safe:animate-draw"
                />
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center gap-1">
                <span className="text-micro font-normal text-fg-muted">
                  {t("phone.of", { answered: answeredWithSource, total: questionsThisMonth })}
                </span>
                <span className="inline-flex h-6 items-center rounded-sm bg-fg px-2.5 text-micro text-card tabular-nums">{share}</span>
              </div>
            </div>
            <span className="text-caption text-fg-muted">{t("phone.period")}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
