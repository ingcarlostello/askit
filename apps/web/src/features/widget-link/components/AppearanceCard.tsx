"use client";

import Image from "next/image";
import { useTranslations } from "next-intl";
import { useId, useRef, useState } from "react";
import { appIcons, Button, Card, ColorField, FieldMessage, SegmentedControl } from "@/components/ui";
import { cx } from "@/lib/cx";
import { COLOR_PRESETS, LOGO_ACCEPT } from "../widget-link.constants";
import type { LogoError } from "../widget-link.types";
import { logoFileError } from "../widget-settings.helpers";
import { useWidgetSettings } from "./WidgetSettingsForm";

// How the bubble and the chat look on the owner's site (design 2f): the color,
// the side of the screen and the logo, saved with the rest by «Guardar
// cambios». Without a name, every control is off.
export function AppearanceCard() {
  const t = useTranslations("widgetLink.look");
  const { form, change, logoSrc, changeLogo, canPublish } = useWidgetSettings();
  const logoMessageId = useId();
  const picker = useRef<HTMLInputElement>(null);
  const [logoError, setLogoError] = useState<LogoError | null>(null);

  async function choose(file: File) {
    const error = logoFileError(file) ?? ((await isReadableImage(file)) ? null : "unreadable");
    setLogoError(error);
    if (error === null) changeLogo(file);
  }

  const pickButton = (label: string) => (
    <Button variant="secondary" onClick={() => picker.current?.click()} aria-describedby={logoMessageId}>
      {label}
    </Button>
  );
  return (
    <Card aria-labelledby="look-card-title" className={cx("flex flex-col gap-5", !canPublish && "opacity-50")}>
      <div className="flex flex-col gap-1">
        <h2 id="look-card-title" className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("subtitle")}</p>
      </div>
      {/* A disabled fieldset turns off every control in it, buttons too. */}
      <fieldset disabled={!canPublish} className="flex min-w-0 flex-col gap-5">
        <ColorField
          label={t("color")}
          value={form.color}
          onValueChange={(color) => change({ color })}
          presets={COLOR_PRESETS.map(({ value, name }) => ({ value, label: t(`presets.${name}`) }))}
          presetsLabel={t("presetsLabel")}
          hint={t("colorHint")}
          error={t("colorError")}
        />
        <div className="flex flex-col gap-2">
          <span aria-hidden className="text-label">
            {t("side")}
          </span>
          <SegmentedControl
            label={t("side")}
            options={[
              { value: "left", label: t("left") },
              { value: "right", label: t("right") },
            ]}
            value={form.position}
            onValueChange={(position) => change({ position })}
          />
        </div>
        <div className="flex flex-col gap-2">
          <span className="text-label">{t("logo")}</span>
          {logoSrc ? (
            <div className="flex flex-wrap items-center gap-3">
              {/* Served as is (unoptimized): from the API at its size, or the
                  file just chosen, from the browser. */}
              <Image
                src={logoSrc}
                alt={t("logoAlt")}
                width={56}
                height={56}
                unoptimized
                className="size-14 rounded-full bg-control object-cover"
              />
              {pickButton(t("change"))}
              <Button variant="secondary" onClick={() => changeLogo(null)}>
                {t("remove")}
              </Button>
            </div>
          ) : (
            <div className="flex flex-wrap items-center gap-x-4 gap-y-3 rounded-lg border-2 border-dashed border-dash p-4">
              <span aria-hidden className="grid size-12 shrink-0 place-items-center rounded-full bg-control">
                <appIcons.image size={20} />
              </span>
              <span className="min-w-0 flex-1 basis-50 text-label text-fg-muted">{t("logoNone")}</span>
              {pickButton(t("chooseFile"))}
            </div>
          )}
          <FieldMessage
            id={logoMessageId}
            error={logoError ? t(`logoErrors.${logoError}`) : undefined}
            hint={t("logoHint")}
          />
          {/* Opened by the buttons above, so it stays out of the tab order. */}
          <input
            ref={picker}
            type="file"
            accept={LOGO_ACCEPT}
            hidden
            onChange={(event) => {
              const file = event.target.files?.[0];
              if (file) void choose(file);
              event.target.value = "";
            }}
          />
        </div>
      </fieldset>
    </Card>
  );
}

// Whether the browser can show the image, as a visitor's would: a damaged file
// is refused before it's saved.
async function isReadableImage(file: File): Promise<boolean> {
  const url = URL.createObjectURL(file);
  try {
    const image = new window.Image();
    image.src = url;
    await image.decode();
    return true;
  } catch {
    return false;
  } finally {
    URL.revokeObjectURL(url);
  }
}
