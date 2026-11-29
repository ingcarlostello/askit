"use client";

import { useTranslations } from "next-intl";
import { Card } from "@/components/ui";
import { CARD_SHADOWS, THEMES } from "../account.constants";
import type { PreferencesChange, PreferencesInput } from "../account.types";
import { SegmentedSetting } from "./SegmentedSetting";

type AppearanceCardProps = {
  preferences: PreferencesInput;
  onChange: (change: PreferencesChange) => void;
};

// The dashboard's look (design 2j): the theme and the card shadow, shown on the
// whole dashboard as soon as they're picked. No preview: the page is one.
export function AppearanceCard({ preferences, onChange }: AppearanceCardProps) {
  const t = useTranslations("account.appearance");

  return (
    <Card aria-labelledby="appearance-title" className="flex flex-col gap-5">
      <div className="flex flex-col gap-1">
        <h2 id="appearance-title" className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("subtitle")}</p>
      </div>
      <SegmentedSetting
        label={t("theme")}
        hint={t("themeHint")}
        options={THEMES.map((theme) => ({ value: theme, label: t(`themes.${theme}`) }))}
        value={preferences.theme}
        onValueChange={(theme) => onChange({ theme })}
      />
      <SegmentedSetting
        label={t("shadow")}
        options={CARD_SHADOWS.map((shadow) => ({ value: shadow, label: t(`shadows.${shadow}`) }))}
        value={preferences.card_shadow}
        onValueChange={(cardShadow) => onChange({ card_shadow: cardShadow })}
      />
    </Card>
  );
}
