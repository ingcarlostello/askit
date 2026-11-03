import { useTranslations } from "next-intl";
import { cx } from "@/lib/cx";
import { PRO_PLAN } from "../landing.constants";
import { SectionHeading } from "./SectionHeading";

export function WhyAskit() {
  const t = useTranslations("landing.why");
  const tiles = [
    { key: "formats", value: String(PRO_PLAN.fileFormats), unit: t("formats.unit"), dark: true },
    { key: "languages", value: "2", unit: "ES · EN", dark: false },
    { key: "install", value: "1", unit: t("install.unit"), dark: false },
    { key: "always", value: "24/7", unit: undefined, dark: false },
  ] as const;

  return (
    <section aria-labelledby="why-title" className="flex flex-col gap-9 pt-14 pb-24">
      <div className="reveal">
        <SectionHeading id="why-title" eyebrow={t("eyebrow")} title={t("title")} />
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {tiles.map((tile) => (
          <div
            key={tile.key}
            className={cx(
              "reveal flex min-h-52.5 flex-col gap-4 rounded-xl p-5",
              tile.dark ? "bg-inverse text-on-inverse" : "bg-card",
            )}
          >
            <span className="text-body-sm">{t(`${tile.key}.label`)}</span>
            <div className="mt-auto flex flex-col gap-2">
              <span className="text-kpi-hero tabular-nums">
                {tile.value}
                {tile.unit && <span className="ml-1.5 text-[0.4em] tracking-normal">{tile.unit}</span>}
              </span>
              <span className={cx("text-label", tile.dark ? "text-on-inverse/70" : "text-fg-muted")}>
                {t(`${tile.key}.note`)}
              </span>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
