"use client";

import { useLocale, useTranslations } from "next-intl";
import { useEffect, useRef, useState, useSyncExternalStore, useTransition, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { appIcons, Button, Card, IconButton, Toast } from "@/components/ui";
import { BOTTOM_BAR_ACTIONS_ID } from "@/features/dashboard/dashboard.constants";
import { cx } from "@/lib/cx";
import { saveAssistantAction } from "../actions/save-assistant.action";
import { isDirty, normalizeText, questionErrors, toForm, withContactKind } from "../assistant.helpers";
import { assistantFormSchema, fieldErrorsOf } from "../assistant.schemas";
import type {
  Assistant,
  AssistantForm as Form,
  FieldErrors,
  GeneratedQuestion,
  Locale,
  PreviewSamples,
  SaveError,
} from "../assistant.types";
import { AssistantColumns } from "./AssistantColumns";
import { AssistantForm } from "./AssistantForm";
import { AssistantPreview, defaultGreeting } from "./AssistantPreview";
import { SuggestionsCard } from "./SuggestionsCard";

type Status = "clean" | "dirty" | "errors" | "saving";

type AssistantWorkspaceProps = {
  saved: Assistant;
  samples: PreviewSamples;
  // Askit's own suggestions, awaited only where they show.
  generated: Promise<GeneratedQuestion[] | null>;
};

// The Assistant's form, its preview and one Save for everything (design 2d).
// Errors show after a first try to save. Below desktop the status, "Preview"
// and Save stay at the bottom of the screen, and the preview opens in a sheet.
export function AssistantWorkspace({ saved: initial, samples, generated: firstGenerated }: AssistantWorkspaceProps) {
  const t = useTranslations("assistant");
  // Saving refreshes the page, which asks for Askit's again; they don't change
  // with the Assistant, so the first answer stays and nothing reloads.
  const [generated] = useState(firstGenerated);
  const dashboardLocale: Locale = useLocale() === "es" ? "es" : "en";
  const [saved, setSaved] = useState(initial);
  const [form, setForm] = useState(() => toForm(initial));
  const [hasTried, setHasTried] = useState(false);
  // The API turned the channel down: its email check is stricter than ours.
  const [isContactRejected, setContactRejected] = useState(false);
  const [toast, setToast] = useState<"saved" | SaveError | null>(null);
  const [isSaving, startSaving] = useTransition();
  const [previewLocale, setPreviewLocale] = useState(dashboardLocale);
  const [isSheetOpen, setSheetOpen] = useState(false);
  // The mobile bottom bar's slot for the page's actions, once in the page.
  const bottomBarSlot = useSyncExternalStore(
    noSubscription,
    () => document.getElementById(BOTTOM_BAR_ACTIONS_ID),
    () => null,
  );

  const parsed = assistantFormSchema.safeParse(form);
  const errors: FieldErrors = hasTried ? (parsed.success ? {} : fieldErrorsOf(parsed.error.issues)) : {};
  if (isContactRejected) errors.contact ??= "invalid";
  const slotErrors = hasTried && form.suggestions.mode === "own" ? questionErrors(form.suggestions.slots) : [];
  const errorCount = Object.keys(errors).length + slotErrors.filter(Boolean).length;
  const status: Status = isSaving
    ? "saving"
    : errorCount > 0
      ? "errors"
      : isDirty(form, toForm(saved))
        ? "dirty"
        : "clean";
  const name = normalizeText(form.name);
  const defaultGreetings = { en: defaultGreeting(samples, "en", name), es: defaultGreeting(samples, "es", name) };

  function change(changes: Partial<Form>) {
    setForm((current) => ({ ...current, ...changes }));
    if (changes.contact) setContactRejected(false);
    setToast(null);
  }

  function save() {
    setHasTried(true);
    if (!parsed.success) return;
    startSaving(async () => {
      const result = await saveAssistantAction(form);
      if (result.ok) {
        setSaved(result.value);
        setForm(toForm(result.value));
        setHasTried(false);
        setToast("saved");
      } else if (result.error === "contactInvalid") {
        setContactRejected(true);
      } else {
        setToast(result.error);
      }
    });
  }

  const preview = (titleId: string, action?: ReactNode) => (
    <AssistantPreview
      form={form}
      saved={saved}
      samples={samples}
      generated={generated}
      locale={previewLocale}
      onLocaleChange={setPreviewLocale}
      titleId={titleId}
      action={action}
    />
  );
  const statusLine = (className?: string) => (
    <SaveStatus status={status} errorCount={errorCount} className={className} />
  );
  const saveButton = (
    <Button onClick={save} disabled={status === "clean" || status === "saving"} className="flex-1 sm:flex-none">
      {status === "saving" ? t("save.saving") : t("save.save")}
    </Button>
  );
  const previewButton = (
    <Button variant="secondary" icon={appIcons.preview} aria-haspopup="dialog" onClick={() => setSheetOpen(true)} className="flex-1 sm:flex-none">
      {t("preview.open")}
    </Button>
  );

  return (
    <>
      <AssistantColumns
        form={
          <>
            <AssistantForm
              form={form}
              errors={errors}
              defaultGreetings={defaultGreetings}
              onChange={change}
              onKindChange={(kind) => change({ contact: withContactKind(form.contact, kind) })}
            />
            <SuggestionsCard
              suggestions={form.suggestions}
              generated={generated}
              errors={slotErrors}
              onChange={(suggestions) => change({ suggestions })}
            />
          </>
        }
        preview={
          <>
            <Card className="min-h-0 overflow-y-auto">{preview("preview-title")}</Card>
            <Card className="flex shrink-0 flex-wrap items-center justify-between gap-x-4 gap-y-3 sm:py-4">
              {statusLine("flex-1 basis-40")}
              {saveButton}
            </Card>
          </>
        }
      />
      {/* Tablet: a bar of its own at the bottom of the screen. Its negative
          margin takes the page's bottom padding, so it ends at the bottom too. */}
      <div className="sticky bottom-0 z-10 -mx-6 mt-3 hidden flex-wrap items-center gap-x-4 gap-y-3 rounded-t-xl bg-card px-6 pt-3 pb-4 shadow-bottom-bar sm:-mb-10 sm:flex lg:hidden">
        {statusLine("flex-1 basis-50")}
        {previewButton}
        {saveButton}
      </div>
      {/* Mobile: above the sections, in the bottom bar. */}
      {bottomBarSlot &&
        createPortal(
          <div className="flex flex-col gap-2.5 border-b border-separator px-4 py-3">
            {statusLine()}
            <div className="flex gap-2">
              {previewButton}
              {saveButton}
            </div>
          </div>,
          bottomBarSlot,
        )}
      <PreviewSheet open={isSheetOpen} onClose={() => setSheetOpen(false)}>
        {preview(
          "preview-sheet-title",
          <IconButton icon={appIcons.close} label={t("preview.close")} size={44} onClick={() => setSheetOpen(false)} />,
        )}
      </PreviewSheet>
      <Toast open={toast !== null} onClose={() => setToast(null)} tone={toast === "saved" ? "default" : "error"} above="bottomBarActions">
        {toast && t(`save.${toast}`)}
      </Toast>
    </>
  );
}

function noSubscription() {
  return () => {};
}

type SaveStatusProps = { status: Status; errorCount: number; className?: string };

// Next to Save: whether everything is saved, and what's left to fix.
function SaveStatus({ status, errorCount, className }: SaveStatusProps) {
  const t = useTranslations("assistant.save");
  const dot = status === "errors" ? "bg-danger" : status === "dirty" ? "bg-neutral" : null;

  return (
    <p role="status" className={cx("flex min-w-0 items-start gap-2 text-label", !dot && "text-fg-muted", className)}>
      {dot && <span aria-hidden className={cx("mt-1.25 size-2 shrink-0 rounded-full", dot)} />}
      {status === "errors" ? t("errors", { count: errorCount }) : t(status)}
    </p>
  );
}

// Tablet and mobile: the preview in a bottom sheet over the form, centered and
// at most 640px wide on tablet, as 2b's sources. A native modal <dialog>
// handles focus, Escape and the inert page behind it.
function PreviewSheet({ open, onClose, children }: { open: boolean; onClose: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (open && dialog && !dialog.open) dialog.showModal();
    if (!open && dialog?.open) dialog.close();
  }, [open]);

  return (
    <dialog
      ref={ref}
      aria-labelledby="preview-sheet-title"
      onClose={onClose}
      onClick={(e) => {
        // A click on the backdrop lands on the dialog element itself.
        if (e.target === e.currentTarget) onClose();
      }}
      className="mx-0 mt-auto mb-0 max-h-[86dvh] w-full max-w-full overflow-y-auto rounded-t-xl bg-card p-0 text-fg shadow-popover backdrop:bg-scrim sm:mx-auto sm:max-w-160"
    >
      <div className="flex flex-col gap-3.5 px-4 pt-2 pb-[max(--spacing(6),env(safe-area-inset-bottom))]">
        <span aria-hidden className="h-1 w-9 self-center rounded-full bg-inset" />
        {children}
      </div>
    </dialog>
  );
}
