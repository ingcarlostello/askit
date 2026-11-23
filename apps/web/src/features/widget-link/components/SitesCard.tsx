"use client";

import { useTranslations } from "next-intl";
import { useId, useRef, useState, type FormEvent } from "react";
import { flushSync } from "react-dom";
import { appIcons, Button, Card, FieldMessage, IconButton } from "@/components/ui";
import { cx } from "@/lib/cx";
import { MAX_SITES, SITE_INPUT_MAX_LENGTH } from "../widget-link.constants";
import type { SiteError } from "../widget-link.types";
import { newSite, shownSite, wwwTwin } from "../widget-settings.helpers";
import { useWidgetSettings } from "./WidgetSettingsForm";

// The sites the widget shows on (design 2f): each one without "https://", to
// remove, and a field that takes a domain or a whole address and keeps its
// origin. After a domain without "www", it offers that one too.
export function SitesCard() {
  const t = useTranslations("widgetLink.sites");
  const { form, change, canPublish, allowLocalSites } = useWidgetSettings();
  const sites = form.allowed_origins;
  const fieldId = useId();
  const messageId = useId();
  const field = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLUListElement>(null);
  const [typed, setTyped] = useState("");
  const [error, setError] = useState<{ reason: SiteError; value: string } | null>(null);
  const [lastAdded, setLastAdded] = useState<string | null>(null);

  const twin = lastAdded !== null && sites.includes(lastAdded) ? wwwTwin(lastAdded) : null;
  const offeredTwin = twin !== null && !sites.includes(twin) && sites.length < MAX_SITES ? twin : null;

  function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (typed.trim() === "") return;
    const site = newSite(sites, typed, allowLocalSites);
    if (!site.ok) {
      setError({ reason: site.error, value: typed.trim() });
      return;
    }
    change({ allowed_origins: [...sites, site.value] });
    setLastAdded(site.value);
    setTyped("");
    setError(null);
  }

  function addTwin(origin: string) {
    change({ allowed_origins: [...sites, origin] });
    field.current?.focus();
  }

  // Focus moves to the next site's button, or the field once none is left.
  function remove(index: number) {
    flushSync(() => change({ allowed_origins: sites.filter((_, at) => at !== index) }));
    setError(null);
    const buttons = list.current?.querySelectorAll("button");
    (buttons?.[Math.min(index, buttons.length - 1)] ?? field.current)?.focus();
  }

  const errorText = error ? t(`errors.${error.reason}`, { value: error.value, max: MAX_SITES }) : undefined;
  return (
    <Card aria-labelledby="sites-card-title" className={cx("flex flex-col gap-4", !canPublish && "opacity-50")}>
      <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
        <div className="flex min-w-0 flex-1 basis-50 flex-col gap-1">
          <h2 id="sites-card-title" className="text-card-title">
            {t("title")}
          </h2>
          <p className="text-caption text-fg-muted">{t("subtitle")}</p>
        </div>
        <span className="shrink-0 text-caption text-fg-muted tabular-nums">
          {t("count", { count: sites.length, max: MAX_SITES })}
        </span>
      </div>
      {sites.length > 0 ? (
        <ul ref={list} className="flex flex-col gap-2">
          {sites.map((origin, index) => (
            <li key={origin} className="flex min-h-12 items-center justify-between gap-3 rounded-full bg-control py-1 pr-1 pl-4">
              <span className="min-w-0 [overflow-wrap:anywhere]">{shownSite(origin)}</span>
              <IconButton
                icon={appIcons.close}
                label={t("remove", { site: shownSite(origin) })}
                size={44}
                on="inset"
                onClick={() => remove(index)}
                disabled={!canPublish}
              />
            </li>
          ))}
        </ul>
      ) : (
        <p className="flex items-start gap-2 text-label">
          <span aria-hidden className="mt-1.25 size-2 shrink-0 rounded-full bg-warning" />
          {t("empty")}
        </p>
      )}
      <form onSubmit={add} className="flex flex-col gap-2">
        <label htmlFor={fieldId} className="text-label">
          {t("addLabel")}
        </label>
        <div className="flex gap-2">
          <input
            ref={field}
            id={fieldId}
            value={typed}
            onChange={(event) => {
              setTyped(event.target.value);
              setError(null);
            }}
            placeholder={t("placeholder")}
            maxLength={SITE_INPUT_MAX_LENGTH}
            inputMode="url"
            autoCapitalize="none"
            autoComplete="off"
            spellCheck={false}
            disabled={!canPublish}
            aria-invalid={error !== null && error.reason !== "full" ? true : undefined}
            aria-describedby={messageId}
            className="h-12 min-w-0 flex-1 rounded-full bg-inset px-5 text-body text-fg placeholder:text-fg-muted aria-invalid:inset-ring-2 aria-invalid:inset-ring-danger"
          />
          <Button type="submit" size="lg" disabled={!canPublish || typed.trim() === ""}>
            {t("add")}
          </Button>
        </div>
        <FieldMessage id={messageId} error={errorText} hint={t("hint")} />
      </form>
      {offeredTwin && (
        // Wraps instead of a Button, whose label stays on one line: a long
        // domain would overflow a phone's card.
        <button
          type="button"
          onClick={() => addTwin(offeredTwin)}
          disabled={!canPublish}
          className="inline-flex min-h-11 max-w-full cursor-pointer items-center gap-2 self-start rounded-full border border-outline px-5 py-2.5 text-left text-body-sm text-fg transition duration-120 ease-out hover:bg-fg/5 disabled:pointer-events-none disabled:opacity-40"
        >
          <appIcons.add size={16} aria-hidden className="shrink-0" />
          <span className="min-w-0 [overflow-wrap:anywhere]">{t("addTwin", { site: shownSite(offeredTwin) })}</span>
        </button>
      )}
    </Card>
  );
}
