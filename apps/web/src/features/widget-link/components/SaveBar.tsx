"use client";

import { useTranslations } from "next-intl";
import { useSyncExternalStore } from "react";
import { createPortal } from "react-dom";
import { Button, Card } from "@/components/ui";
import { BOTTOM_BAR_ACTIONS_ID } from "@/features/dashboard/dashboard.constants";
import { cx } from "@/lib/cx";
import { useWidgetSettings } from "./WidgetSettingsForm";

// «Guardar cambios» and whether everything is saved (design 2f): on a desktop,
// a card under the link's.
export function SaveCard() {
  return (
    <Card className="hidden flex-wrap items-center justify-between gap-x-4 gap-y-3 sm:py-4 lg:flex">
      <SaveStatus className="flex-1 basis-40" />
      <SaveButton />
    </Card>
  );
}

// Below a desktop: a bar of its own at the bottom of a tablet's screen, and on
// a phone, above the sections in the bottom bar.
export function SaveBar() {
  // The phone's bottom bar's slot for the page's actions, once in the page.
  const bottomBarSlot = useSyncExternalStore(
    noSubscription,
    () => document.getElementById(BOTTOM_BAR_ACTIONS_ID),
    () => null,
  );

  return (
    <>
      {/* Its negative margin takes the page's bottom padding, so it ends at
          the bottom too. */}
      <div className="sticky bottom-0 z-10 -mx-6 mt-3 hidden flex-wrap items-center gap-x-4 gap-y-3 rounded-t-xl bg-card px-6 pt-3 pb-4 shadow-bottom-bar sm:-mb-10 sm:flex lg:hidden">
        <SaveStatus className="flex-1 basis-50" />
        <SaveButton />
      </div>
      {bottomBarSlot &&
        createPortal(
          <div className="flex flex-col gap-2.5 border-b border-separator px-4 py-3">
            <SaveStatus />
            <SaveButton className="w-full" />
          </div>,
          bottomBarSlot,
        )}
    </>
  );
}

function noSubscription() {
  return () => {};
}

// Everything saved, changes waiting, or no name to publish with yet.
function SaveStatus({ className }: { className?: string }) {
  const t = useTranslations("widgetLink.save");
  const { isDirty, canPublish } = useWidgetSettings();
  const status = !canPublish ? "locked" : isDirty ? "dirty" : "clean";

  return (
    <p role="status" className={cx("flex min-w-0 items-start gap-2 text-label", status !== "dirty" && "text-fg-muted", className)}>
      {status === "dirty" && <span aria-hidden className="mt-1.25 size-2 shrink-0 rounded-full bg-warning" />}
      {t(status)}
    </p>
  );
}

function SaveButton({ className }: { className?: string }) {
  const t = useTranslations("widgetLink.save");
  const { save, isDirty, isSaving, canPublish } = useWidgetSettings();

  return (
    <Button onClick={save} disabled={!canPublish || !isDirty || isSaving} className={className}>
      {isSaving ? t("saving") : t("save")}
    </Button>
  );
}
