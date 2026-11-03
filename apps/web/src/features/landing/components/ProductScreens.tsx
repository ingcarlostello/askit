import { File } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { ValueTag } from "@/components/ui/ValueTag";
import { cx } from "@/lib/cx";
import { SAMPLE_QUESTIONS_PER_DAY, SAMPLE_STATS } from "../landing.constants";

// The Pro panel drawn at 1280 × 800 for the laptop mockup, with sample data
// from La Terraza. Customer messages stay in the language they were asked in.

const TABS = ["overview", "conversations", "widget", "documents", "assistant"] as const;
type Tab = (typeof TABS)[number];

function AppScreen({ activeTab, title, children }: { activeTab: Tab; title: string; children: ReactNode }) {
  const t = useTranslations("landing.features.app");
  return (
    <div className="h-full bg-canvas text-fg">
      <div className="flex items-center gap-5 px-8 py-4">
        <AskitLogo className="h-7.5" />
        <div className="ml-3 flex gap-1">
          {TABS.map((tab) => (
            <span
              key={tab}
              className={cx(
                "inline-flex h-10.5 items-center rounded-full px-4.5 text-body-sm",
                tab === activeTab ? "bg-inverse text-on-inverse" : "bg-control",
              )}
            >
              {t(`tabs.${tab}`)}
            </span>
          ))}
        </div>
        <span className="ml-auto inline-flex h-10.5 items-center gap-2 rounded-full bg-control pr-3.5 pl-1.5 text-body-sm">
          <span className="grid size-7.5 place-items-center rounded-full bg-inset text-micro">LT</span>
          La Terraza
        </span>
        <span className="grid size-10 place-items-center rounded-full bg-card text-label font-medium">AM</span>
      </div>
      <div className="flex flex-col gap-5 pt-3 pr-8 pl-25">
        <span className="text-display">{title}</span>
        {children}
      </div>
    </div>
  );
}

function Panel({ className, children }: { className?: string; children: ReactNode }) {
  return <div className={cx("flex flex-col gap-2.5 rounded-xl bg-card p-5", className)}>{children}</div>;
}

export function ConversationsScreen() {
  const t = useTranslations("landing.features.app.conversations");
  const items = [
    { text: "¿Tienen opciones vegetarianas?", meta: t("meta1"), selected: true },
    { text: "Do you deliver to the airport?", meta: t("meta2"), warning: true },
    { text: "Can I cancel the same day?", meta: t("meta3") },
    { text: "¿En qué año se extinguieron los dinosaurios?", meta: t("meta4") },
  ];

  return (
    <AppScreen activeTab="conversations" title={t("title")}>
      <div className="flex gap-4">
        <Panel className="flex-5">
          <span className="text-card-title">{t("all")}</span>
          {items.map((item) => (
            <div
              key={item.text}
              className={cx("flex flex-col gap-1.5 rounded-lg px-4 py-3.5", item.selected ? "bg-lime text-black" : "bg-control")}
            >
              <span className="text-body">{item.text}</span>
              <span className={cx("flex items-center gap-1.5 text-caption", !item.selected && "text-fg-muted")}>
                {item.warning && <span aria-hidden className="size-1.75 rounded-full bg-warning" />}
                {item.meta}
              </span>
            </div>
          ))}
        </Panel>
        <Panel className="flex-7 gap-4">
          <span className="text-name">
            {t("visitor")} <span className="text-caption text-fg-muted">{t("visitorMeta")}</span>
          </span>
          <div className="self-end rounded-[16px_16px_4px_16px] bg-inset px-4 py-3 text-[15px]">
            ¿Tienen opciones vegetarianas?
          </div>
          <div className="max-w-[85%] self-start rounded-[4px_16px_16px_16px] bg-control px-4 py-3 text-[15px] leading-[22px]">
            Sí, tenemos 4 platos vegetarianos: risotto de hongos, lasaña de berenjena, bowl de vegetales asados y
            ensalada de la huerta.
          </div>
          <span className="inline-flex h-8 items-center gap-1.5 self-start rounded-md bg-inset px-3 text-label">
            <File size={13} aria-hidden />
            {t("source")}
          </span>
          <div className="flex flex-col gap-2 rounded-lg bg-inset p-4 text-body-sm text-fg-muted">
            <span className="text-label text-fg">{t("passage")}</span>
            <span>
              …Del huerto:{" "}
              <mark className="rounded-[4px] bg-lime-pale px-0.75 text-black">
                risotto de hongos, lasaña de berenjena, bowl de vegetales asados
              </mark>{" "}
              y ensalada de la huerta…
            </span>
          </div>
        </Panel>
      </div>
    </AppScreen>
  );
}

export function OverviewScreen() {
  const t = useTranslations("landing.features.app.overview");
  const format = useFormatter();
  const max = Math.max(...SAMPLE_QUESTIONS_PER_DAY);
  const kpis = [
    { label: t("answered"), value: SAMPLE_STATS.answeredWithSource, dark: true },
    { label: t("notInDocs"), value: SAMPLE_STATS.notInDocuments, dark: false },
    { label: t("questions"), value: SAMPLE_STATS.questionsThisMonth, dark: false },
  ];
  const gaps = [
    { text: t("gap1"), count: 6 },
    { text: t("gap2"), count: 4 },
    { text: "¿Parqueadero?", count: 3 },
  ];

  return (
    <AppScreen activeTab="overview" title={t("title")}>
      <div className="flex gap-4">
        {kpis.map((kpi) => (
          <div
            key={kpi.label}
            className={cx(
              "flex h-42.5 flex-1 flex-col justify-between rounded-xl p-5 text-body-sm",
              kpi.dark ? "bg-inverse text-on-inverse" : "bg-card",
            )}
          >
            <span>{kpi.label}</span>
            <span className="text-kpi-hero tabular-nums">{format.number(kpi.value)}</span>
          </div>
        ))}
      </div>
      <div className="flex gap-4">
        <Panel className="flex-8 gap-3.5">
          <span className="text-card-title">{t("perDay")}</span>
          <div className="flex h-52.5 items-end gap-2.5">
            {SAMPLE_QUESTIONS_PER_DAY.map((value, i) => {
              const isFocus = i === SAMPLE_QUESTIONS_PER_DAY.length - 1;
              return (
                <div key={i} className="flex h-full flex-1 flex-col items-center justify-end gap-1.5">
                  {isFocus && <ValueTag>{format.number(value)}</ValueTag>}
                  <span
                    style={{ height: `${Math.round((value / max) * 170)}px`, animationDelay: `${i * 40}ms` }}
                    className={cx(
                      "w-full origin-bottom rounded-md motion-safe:animate-grow",
                      isFocus ? "bg-hatch" : "bg-inset",
                    )}
                  />
                </div>
              );
            })}
          </div>
        </Panel>
        <Panel className="flex-4">
          <span className="text-card-title">{t("gaps")}</span>
          {gaps.map((gap) => (
            <div key={gap.text} className="flex justify-between rounded-lg bg-control px-3.5 py-3 text-body-sm">
              <span>{gap.text}</span>
              <span className="text-fg-muted">{gap.count}×</span>
            </div>
          ))}
          <span className="mt-1 inline-flex h-10 items-center self-start rounded-full bg-inverse px-4 text-body-sm text-on-inverse">
            {t("add")}
          </span>
        </Panel>
      </div>
    </AppScreen>
  );
}

export function WidgetScreen() {
  const t = useTranslations("landing.features.app.widget");
  return (
    <AppScreen activeTab="widget" title={t("title")}>
      <div className="flex gap-4">
        <div className="flex flex-5 flex-col gap-4">
          <Panel className="gap-3">
            <span className="text-card-title">{t("install")}</span>
            <code className="rounded-lg bg-inset p-4 font-mono text-label">
              {'<script src="https://askit.site/w.js" data-key="pk_live_…"></script>'}
            </code>
            <span className="inline-flex h-10 items-center self-start rounded-full bg-inverse px-4 text-body-sm text-on-inverse">
              {t("copy")}
            </span>
          </Panel>
          <div className="flex flex-col gap-2.5 rounded-xl bg-lime p-5 text-black">
            <span className="text-card-title">
              {t("link")}
              <span className="ml-1.5 inline-flex h-5.5 items-center rounded-full bg-black px-2 align-middle text-micro font-normal text-white">
                {t("live")}
              </span>
            </span>
            <span className="text-[26px] tracking-[-0.02em]">askit.site/c/la-terraza</span>
          </div>
        </div>
        <div className="relative h-117.5 flex-7 overflow-hidden rounded-xl bg-card">
          <div className="flex flex-col gap-3 p-7">
            <span className="h-3.5 w-2/5 rounded-full bg-inset" />
            <span className="h-7 w-3/5 rounded-full bg-inset" />
            <span className="h-7 w-1/2 rounded-full bg-inset" />
            <span className="mt-2 h-37.5 w-65 rounded-lg bg-control bg-hatch" />
          </div>
          <div className="absolute right-5 bottom-22 w-75 overflow-hidden rounded-lg bg-white text-black shadow-widget">
            <div className="bg-demo-brand px-3.5 py-3 text-body-sm text-white">La Terraza</div>
            <div className="flex flex-col gap-2 bg-control p-3 text-label">
              <span className="self-end rounded-[12px_12px_4px_12px] bg-fg px-3 py-2 text-card">{t("question")}</span>
              <span className="self-start rounded-[4px_12px_12px_12px] bg-white px-3 py-2">{t("answer")}</span>
              <span className="inline-flex h-5.5 items-center self-start rounded-sm bg-inset px-2 text-micro font-normal">
                {t("source")}
              </span>
            </div>
          </div>
          <span aria-hidden className="absolute right-5 bottom-5 size-14 rounded-full bg-demo-brand" />
        </div>
      </div>
    </AppScreen>
  );
}
