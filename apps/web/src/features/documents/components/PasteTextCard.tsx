"use client";

import { useTranslations } from "next-intl";
import { useActionState } from "react";
import { Button, Card, Textarea, TextInput } from "@/components/ui";
import { pasteTextAction } from "../actions/paste-text.action";
import { PASTE_SECTION_ID, PASTE_TEXT_MAX_CHARS, PASTE_TITLE_MAX_LENGTH } from "../documents.constants";
import { toMegabytes } from "@/utils/megabytes.utils";
import type { PasteTextState } from "../documents.types";
import { useDocumentsWorkspace } from "./DocumentsWorkspace";

const INITIAL_STATE: PasteTextState = { status: "idle" };

// "Paste text": an FAQ or any text becomes a Markdown document (plan, 5.4).
// After saving, the form empties itself (React resets it after the action)
// and the new document shows as queued.
export function PasteTextCard() {
  const t = useTranslations("documents.paste");
  const { isFull, limitBytes } = useDocumentsWorkspace();
  const [state, formAction, isPending] = useActionState(pasteTextAction, INITIAL_STATE);

  const errors = state.status === "error" ? state.fieldErrors : {};
  const values = state.status === "error" ? state.values : undefined;
  const formError = state.status === "error" ? state.formError : undefined;
  const limits = { max: PASTE_TITLE_MAX_LENGTH, maxChars: PASTE_TEXT_MAX_CHARS, limit: toMegabytes(limitBytes) };

  return (
    <Card id={PASTE_SECTION_ID} aria-labelledby="paste-text-title" className="flex scroll-mt-4 flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h2 id="paste-text-title" className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("subtitle")}</p>
      </div>
      <form action={formAction} noValidate className="flex flex-col gap-4">
        <TextInput
          name="title"
          label={t("titleLabel")}
          placeholder={t("titlePlaceholder")}
          defaultValue={values?.title}
          error={errors.title && t(`errors.${errors.title}`, limits)}
        />
        <Textarea
          name="text"
          label={t("textLabel")}
          placeholder={t("textPlaceholder")}
          defaultValue={values?.text}
          error={errors.text && t(`errors.${errors.text}`, limits)}
        />
        {formError && (
          <p role="alert" className="flex items-center gap-2 text-label">
            <span aria-hidden className="size-2 shrink-0 rounded-full bg-danger" />
            {t(`errors.${formError}`, limits)}
          </p>
        )}
        <Button type="submit" disabled={isFull || isPending} className="w-full sm:w-auto sm:self-start">
          {isPending ? t("saving") : t("save")}
        </Button>
      </form>
    </Card>
  );
}
