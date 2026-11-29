"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { Button, Card, ConfirmDialog, FieldMessage } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { LEGAL_PATHS } from "@/lib/site.constants";
import { DELETE_GOES, DELETE_STAYS } from "../account.constants";
import { useDeleteAccount } from "../hooks/use-delete-account";

// Deleting the account (design 2j; Ley 1581): a danger card, then a dialog that
// says what goes and what stays a while, with the word to type. A plan still
// charging gets the note that it's canceled at once, and where to ask for the
// first payment's refund before deleting.
export function DeleteAccountCard({ isPaying }: { isPaying: boolean }) {
  const t = useTranslations("account.delete");
  const { state, open, cancel, confirm } = useDeleteAccount();
  const isBusy = state === "deleting" || state === "deleted";

  return (
    <Card aria-labelledby="delete-account-title" className="flex flex-col gap-4 border-l-3 border-danger">
      <div className="flex flex-col gap-1">
        <h2 id="delete-account-title" className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("body")}</p>
      </div>
      <Button
        variant="secondary"
        onClick={state === "failed" ? confirm : open}
        disabled={isBusy}
        className="self-start"
      >
        {state === "deleting" ? t("deleting") : state === "failed" ? t("retry") : t("button")}
      </Button>
      <div role="status" aria-live="polite">
        {state === "failed" && <FieldMessage id="delete-account-message" error={t("failed")} />}
        {state === "deleted" && <p className="text-body-sm">{t("deleted")}</p>}
      </div>
      <ConfirmDialog
        open={state === "confirming"}
        title={t("dialog.title")}
        description={t("dialog.description")}
        confirmLabel={t("dialog.confirm")}
        cancelLabel={t("dialog.cancel")}
        onConfirm={confirm}
        onCancel={cancel}
        confirmWord={{ word: t("dialog.word"), label: t("dialog.wordLabel", { word: t("dialog.word") }) }}
        details={
          <div className="flex flex-col gap-3 text-body-sm">
            <DetailList title={t("dialog.goesTitle")} items={DELETE_GOES.map((key) => t(`dialog.goes.${key}`))} />
            <DetailList title={t("dialog.staysTitle")} items={DELETE_STAYS.map((key) => t(`dialog.stays.${key}`))} />
            {isPaying && (
              <div className="flex flex-col gap-1 rounded-md border-l-3 border-warning bg-control px-4 py-3">
                <p>{t("dialog.plan")}</p>
                <p>
                  {t.rich("dialog.refund", {
                    link: (chunks: ReactNode) => (
                      <Link href={LEGAL_PATHS.refunds} target="_blank" rel="noopener" className="underline">
                        {chunks}
                      </Link>
                    ),
                  })}
                </p>
              </div>
            )}
          </div>
        }
      />
    </Card>
  );
}

function DetailList({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="flex flex-col gap-1">
      <p className="text-label">{title}</p>
      <ul className="flex list-disc flex-col gap-0.5 pl-5 text-fg-muted">
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </div>
  );
}
