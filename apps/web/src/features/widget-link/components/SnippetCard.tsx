import { getTranslations } from "next-intl/server";
import { Card, CopyButton } from "@/components/ui";
import { cx } from "@/lib/cx";
import { WidgetSwitch } from "./WidgetSwitch";

// The widget's card (design 2f): its switch, the line to paste, how, and what
// a site with its own Content-Security-Policy must allow.
export async function SnippetCard({ snippet, canPublish }: { snippet: string; canPublish: boolean }) {
  const t = await getTranslations("widgetLink");

  return (
    <Card aria-labelledby="widget-card-title" className={cx("flex flex-col gap-4", !canPublish && "opacity-50")}>
      <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-3">
        <div className="flex min-w-0 flex-1 basis-65 flex-col gap-1">
          <h2 id="widget-card-title" className="text-card-title">
            {t("widget.title")}
          </h2>
          <p className="text-caption text-fg-muted">{t("widget.subtitle")}</p>
        </div>
        <WidgetSwitch />
      </div>
      <div className="flex flex-col gap-2">
        <span id="widget-code-label" className="text-label">
          {t("widget.codeLabel")}
        </span>
        <pre
          aria-labelledby="widget-code-label"
          className="rounded-lg bg-control px-4 py-3.5 font-mono text-label break-all whitespace-pre-wrap"
        >
          <code>{snippet}</code>
        </pre>
      </div>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <CopyButton
          value={snippet}
          label={t("widget.copyCode")}
          copiedLabel={t("copied")}
          variant="primary"
          disabled={!canPublish}
        />
        <p className="min-w-0 flex-1 basis-55 text-label text-fg-muted">{t("widget.help")}</p>
      </div>
      <div className="flex flex-col gap-1 rounded-lg bg-control px-4 py-3 text-label">
        <p className="font-medium">{t("widget.cspTitle")}</p>
        <p className="text-fg-muted">{t("widget.cspBody")}</p>
      </div>
    </Card>
  );
}
