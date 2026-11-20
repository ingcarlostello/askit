"use client";

import { useTranslations } from "next-intl";
import { useId, useOptimistic, useState, useTransition, type FormEvent } from "react";
import { appIcons, Button, buttonStyles, Card, CopyButton, FieldMessage, Toggle } from "@/components/ui";
import { cx } from "@/lib/cx";
import { PUBLIC_SLUG_MAX_LENGTH } from "@/lib/site.constants";
import { setLinkAddressAction } from "../actions/set-link-address.action";
import { setLinkEnabledAction } from "../actions/set-link-enabled.action";
import type { LinkChangeError, LinkQr, LinkSettings } from "../widget-link.types";

type LinkCardProps = {
  link: LinkSettings;
  // The address's prefix as shown, "askit.site/c/".
  addressPrefix: string;
  // With an address: the link, as opened and as shown, and its QR.
  saved: { url: string; shownUrl: string; qr: LinkQr } | null;
  // Without a name the business can't publish yet (design 2f).
  canPublish: boolean;
};

// The Public link card (design 2f): the address, chosen once, then the link
// to copy or open, its QR to print, and the switch, which applies at once.
export function LinkCard({ link, addressPrefix, saved, canPublish }: LinkCardProps) {
  const t = useTranslations("widgetLink");
  const fieldId = useId();
  const messageId = useId();
  const [address, setAddress] = useState("");
  const [error, setError] = useState<LinkChangeError | null>(null);
  const [isSaving, startSaving] = useTransition();
  const [, startSwitching] = useTransition();
  const [isEnabled, setOptimisticEnabled] = useOptimistic(link.enabled);

  function saveAddress(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    startSaving(async () => {
      const result = await setLinkAddressAction(address);
      setError(result.ok ? null : result.error);
    });
  }

  function switchLink(enabled: boolean) {
    startSwitching(async () => {
      setOptimisticEnabled(enabled);
      const result = await setLinkEnabledAction(enabled);
      setError(result.ok ? null : result.error);
    });
  }

  const fieldError = error !== null && error !== "switch" ? t(`link.errors.${error}`) : undefined;
  return (
    <Card aria-labelledby="link-card-title" className={cx("flex flex-col gap-4", !canPublish && "opacity-50")}>
      <div className="flex flex-col gap-1">
        <h2 id="link-card-title" className="text-card-title">
          {t("link.title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("link.subtitle")}</p>
      </div>
      {saved ? (
        <>
          <div className="flex flex-wrap items-center gap-x-3 gap-y-2 rounded-lg bg-control py-3 pr-3 pl-4">
            <span className="min-w-0 flex-1 basis-45 [overflow-wrap:anywhere]">{saved.shownUrl}</span>
            <div className="flex gap-2">
              <CopyButton value={saved.url} label={t("link.copy")} copiedLabel={t("copied")} on="inset" />
              <a
                href={saved.url}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={t("link.open")}
                title={t("link.open")}
                className="grid size-11 place-items-center rounded-full bg-raised text-fg hover:bg-card"
              >
                <appIcons.external size={16} aria-hidden />
              </a>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-4">
            <svg
              viewBox={`-4 -4 ${saved.qr.size + 8} ${saved.qr.size + 8}`}
              role="img"
              aria-label={t("link.qrLabel", { address: saved.shownUrl })}
              className="size-38 shrink-0 rounded-md outline outline-separator"
            >
              <rect x="-4" y="-4" width={saved.qr.size + 8} height={saved.qr.size + 8} className="fill-white" />
              <path d={saved.qr.path} className="fill-black" />
            </svg>
            <div className="flex min-w-0 flex-1 basis-40 flex-col items-start gap-2.5">
              <p className="text-label text-fg-muted">{t("link.qrHint")}</p>
              <a href={saved.qr.png} download={`askit-qr-${link.address}.png`} className={buttonStyles({ variant: "secondary" })}>
                <appIcons.download size={16} aria-hidden />
                {t("link.downloadQr")}
              </a>
            </div>
          </div>
        </>
      ) : (
        <form onSubmit={saveAddress} className="flex flex-col gap-2">
          <label htmlFor={fieldId} className="text-label">
            {t("link.addressLabel")}
          </label>
          <div
            className={cx(
              "flex h-12 items-center rounded-full bg-inset pr-1.5 pl-5",
              fieldError && "inset-ring-2 inset-ring-danger",
            )}
          >
            <span aria-hidden className="shrink-0 text-fg-muted">
              {addressPrefix}
            </span>
            <input
              id={fieldId}
              value={address}
              onChange={(event) => setAddress(event.target.value)}
              maxLength={PUBLIC_SLUG_MAX_LENGTH}
              autoCapitalize="none"
              autoComplete="off"
              spellCheck={false}
              disabled={!canPublish || isSaving}
              aria-invalid={fieldError ? true : undefined}
              aria-describedby={messageId}
              className="h-11 min-w-0 flex-1 bg-transparent px-1 text-body text-fg outline-none"
            />
          </div>
          <FieldMessage id={messageId} error={fieldError} hint={t("link.addressHint")} />
          <Button type="submit" disabled={!canPublish || isSaving || address.trim() === ""} className="self-start">
            {t("link.saveAddress")}
          </Button>
        </form>
      )}
      <div className="flex flex-col gap-1 border-t border-separator pt-4">
        <Toggle
          label={t("link.switch")}
          // Without an address the link can't be on, whatever was stored.
          checked={saved !== null && isEnabled}
          onCheckedChange={switchLink}
          disabled={!canPublish || saved === null}
        />
        <p className="text-label text-fg-muted">{saved ? t("link.onNote") : t("link.noAddressNote")}</p>
        {error === "switch" && <FieldMessage id={`${messageId}-switch`} error={t("link.errors.switch")} />}
      </div>
      <p className="text-caption text-fg-muted">{saved ? t("link.footSet") : t("link.footNew")}</p>
    </Card>
  );
}
