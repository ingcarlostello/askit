import { useTranslations } from "next-intl";
import { SECTION_IDS } from "../landing.constants";
import { FeatureCarousel } from "./FeatureCarousel";
import { ConversationsScreen, OverviewScreen, WidgetScreen } from "./ProductScreens";
import { SectionHeading } from "./SectionHeading";

export function FeatureShowcase() {
  const t = useTranslations("landing.features");
  const slides = [
    { key: "sources", screen: <ConversationsScreen /> },
    { key: "gaps", screen: <OverviewScreen /> },
    { key: "widget", screen: <WidgetScreen /> },
  ] as const;

  return (
    <section id={SECTION_IDS.features} aria-labelledby="features-title" className="scroll-mt-4 pb-24">
      <div className="reveal flex flex-col items-center gap-9 rounded-2xl bg-card px-4 pt-10 pb-6 sm:px-6 sm:pt-14 sm:pb-8">
        <SectionHeading id="features-title" eyebrow={t("eyebrow")} title={t("title")} text={t("text")} onWhite />
        <FeatureCarousel
          previousLabel={t("previous")}
          nextLabel={t("next")}
          slides={slides.map((slide) => ({
            title: t(`slides.${slide.key}.title`),
            text: t(`slides.${slide.key}.text`),
            alt: t(`slides.${slide.key}.alt`),
            screen: slide.screen,
          }))}
        />
      </div>
    </section>
  );
}
