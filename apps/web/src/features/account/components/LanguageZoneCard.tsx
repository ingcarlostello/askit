"use client";

import { useTranslations } from "next-intl";
import { useState, useTransition } from "react";
import { Card, SegmentedControl, Select, Toast } from "@/components/ui";
import { usePathname, useRouter } from "@/i18n/navigation";
import { savePreferencesAction } from "../actions/save-preferences.action";
import type { PreferencesInput, ZoneGroup } from "../account.types";

type LanguageZoneCardProps = {
  preferences: PreferencesInput;
  zoneGroups: ZoneGroup[];
  // The browser's zone, which "Automatic" follows; null until it has told it.
  detectedZone: string | null;
};

type Notice = "saved" | "failed";

// The select's value for "Automatic": no zone of the account's own.
const AUTOMATIC = "";

// The dashboard's language and time zone (design 2j), which apply at once. The
// language is the dashboard's only ES / EN switch, and its emails' language:
// once saved, the page opens in it. A change that doesn't save goes back, and
// a toast says so. One change at a time.
export function LanguageZoneCard({ preferences, zoneGroups, detectedZone }: LanguageZoneCardProps) {
  const t = useTranslations("account.languageZone");
  const router = useRouter();
  const pathname = usePathname();
  const [current, setCurrent] = useState(preferences);
  const [notice, setNotice] = useState<Notice | null>(null);
  const [isSaving, startSaving] = useTransition();

  function save(change: Partial<PreferencesInput>) {
    if (isSaving) return;
    const previous = current;
    const next = { ...current, ...change };
    setCurrent(next);
    startSaving(async () => {
      const result = await savePreferencesAction(next);
      if (!result.ok) {
        setCurrent(previous);
        setNotice("failed");
        return;
      }
      if (next.locale !== previous.locale) {
        router.replace(pathname, { locale: next.locale });
        return;
      }
      setNotice("saved");
    });
  }

  return (
    <Card aria-labelledby="language-zone-title" className="flex flex-col gap-5">
      <h2 id="language-zone-title" className="text-card-title">
        {t("title")}
      </h2>
      <div className="flex flex-col gap-2">
        {/* The group's own name is its aria-label: this one is only seen. */}
        <span aria-hidden className="text-label">
          {t("language")}
        </span>
        <SegmentedControl
          label={t("language")}
          options={[
            { value: "es", label: t("languages.es") },
            { value: "en", label: t("languages.en") },
          ]}
          value={current.locale}
          onValueChange={(locale) => save({ locale })}
        />
        <p className="text-caption text-fg-muted">{t("languageHint")}</p>
      </div>
      <div className="flex flex-col gap-2">
        <Select
          label={t("zone")}
          value={current.time_zone ?? AUTOMATIC}
          onChange={(event) => save({ time_zone: event.target.value || null })}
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
      <Toast
        open={notice !== null}
        onClose={() => setNotice(null)}
        tone={notice === "failed" ? "error" : "default"}
        above="bottomBar"
      >
        {notice !== null && t(`notices.${notice}`)}
      </Toast>
    </Card>
  );
}
