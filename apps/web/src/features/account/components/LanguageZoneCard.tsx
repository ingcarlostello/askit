"use client";

import { useTranslations } from "next-intl";
import { Card, Select } from "@/components/ui";
import type { PreferencesChange, PreferencesInput, ZoneGroup } from "../account.types";
import { SegmentedSetting } from "./SegmentedSetting";

type LanguageZoneCardProps = {
  preferences: PreferencesInput;
  onChange: (change: PreferencesChange) => void;
  isSaving: boolean;
  zoneGroups: ZoneGroup[];
  // The browser's zone, which "Automatic" follows; null until it has told it.
  detectedZone: string | null;
};

// The select's value for "Automatic": no zone of the account's own.
const AUTOMATIC = "";

// The dashboard's language and time zone (design 2j). The language is the
// dashboard's only ES / EN switch, and its emails' language.
export function LanguageZoneCard({ preferences, onChange, isSaving, zoneGroups, detectedZone }: LanguageZoneCardProps) {
  const t = useTranslations("account.languageZone");

  return (
    <Card aria-labelledby="language-zone-title" className="flex flex-col gap-5">
      <h2 id="language-zone-title" className="text-card-title">
        {t("title")}
      </h2>
      <SegmentedSetting
        label={t("language")}
        hint={t("languageHint")}
        options={[
          { value: "es", label: t("languages.es") },
          { value: "en", label: t("languages.en") },
        ]}
        value={preferences.locale}
        onValueChange={(locale) => onChange({ locale })}
      />
      <div className="flex flex-col gap-2">
        <Select
          label={t("zone")}
          value={preferences.time_zone ?? AUTOMATIC}
          onChange={(event) => onChange({ time_zone: event.target.value || null })}
          disabled={isSaving}
        >
          <option value={AUTOMATIC}>
            {detectedZone ? t("automaticDetected", { zone: detectedZone }) : t("automatic")}
          </option>
          {zoneGroups.map(({ region, zones }) => (
            <optgroup key={region} label={t(`regions.${region}`)}>
              {zones.map(({ value, label }) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </optgroup>
          ))}
        </Select>
        <p className="text-caption text-fg-muted">{t("zoneHint")}</p>
      </div>
    </Card>
  );
}
