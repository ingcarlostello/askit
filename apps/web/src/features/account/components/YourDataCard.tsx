"use client";

import { useFormatter, useTranslations } from "next-intl";
import { Button, Card, FieldMessage } from "@/components/ui";
import { useDataExport } from "../hooks/use-data-export";

// Your data (design 2j; Ley 1581): a ZIP with everything Askit keeps of the
// account and its business, at most 5 an hour. `timeZone` is the account's
// own, so the time to try again reads as the dashboard's do.
export function YourDataCard({ timeZone }: { timeZone: string | undefined }) {
  const t = useTranslations("account.data");
  const format = useFormatter();
  const { state, download } = useDataExport();
  const isPreparing = state.kind === "preparing";

  return (
    <Card aria-labelledby="your-data-title" className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h2 id="your-data-title" className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("body")}</p>
      </div>
      <Button variant="secondary" onClick={download} disabled={isPreparing} className="self-start">
        {isPreparing ? t("preparing") : t("download")}
      </Button>
      <div role="status" aria-live="polite">
        {state.kind === "failed" && <FieldMessage id="your-data-message" error={t("failed")} />}
        {state.kind === "rateLimited" && (
          <FieldMessage
            id="your-data-message"
            warning
            hint={t("rateLimited", { time: format.dateTime(state.until, { timeStyle: "short", timeZone }) })}
          />
        )}
      </div>
    </Card>
  );
}
