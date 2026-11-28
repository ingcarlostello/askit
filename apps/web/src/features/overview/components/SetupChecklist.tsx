import { useTranslations } from "next-intl";
import { appIcons, Card } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { CHECKLIST_STEPS } from "../overview.constants";
import { checklistProgress } from "../overview.helpers";
import type { Checklist } from "../overview.types";

const TITLE_ID = "overview-checklist-title";

// The setup steps, each a link to the section where it's done (design 2i).
// Overview shows it until all five are done.
export function SetupChecklist({ checklist }: { checklist: Checklist }) {
  const t = useTranslations("overview.checklist");
  const { done, total } = checklistProgress(checklist);

  return (
    <Card aria-labelledby={TITLE_ID} className="flex flex-col gap-4">
      <div className="flex items-baseline justify-between gap-3">
        <h2 id={TITLE_ID} className="text-card-title">
          {t("title")}
        </h2>
        <span className="shrink-0 text-label text-fg-muted tabular-nums">{t("progress", { done, total })}</span>
      </div>
      <ol className="flex flex-col gap-2">
        {CHECKLIST_STEPS.map((step) => {
          const isDone = checklist[step.field];
          return (
            <li key={step.key}>
              <Link
                href={step.href}
                className="flex min-h-11 items-center gap-3 rounded-lg bg-inset px-3 py-2.5 transition-colors duration-120 hover:bg-control"
              >
                <span
                  aria-hidden
                  className={cx(
                    "grid size-6 shrink-0 place-items-center rounded-full",
                    isDone ? "bg-inverse text-on-inverse" : "border border-outline",
                  )}
                >
                  {isDone && <appIcons.copied size={14} />}
                </span>
                <span className={cx("min-w-0 grow text-body-sm", isDone && "text-fg-muted")}>
                  {t(`steps.${step.key}`)}
                  <span className="sr-only">{` · ${isDone ? t("done") : t("pending")}`}</span>
                </span>
                <appIcons.send size={16} aria-hidden className="shrink-0 text-fg-muted" />
              </Link>
            </li>
          );
        })}
      </ol>
    </Card>
  );
}
