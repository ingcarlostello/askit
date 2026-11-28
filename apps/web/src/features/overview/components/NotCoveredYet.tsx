import { useTranslations } from "next-intl";
import { buttonStyles, Card } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import type { UncoveredGroup } from "../overview.types";

const TITLE_ID = "overview-uncovered-title";

// The most asked open groups of "Not in your documents" (design 2i), each
// opening in Uncovered questions.
export function NotCoveredYet({ groups, className }: { groups: UncoveredGroup[]; className?: string }) {
  const t = useTranslations("overview.uncovered");

  return (
    <Card aria-labelledby={TITLE_ID} className={cx("flex flex-col gap-4", className)}>
      <div className="flex flex-col gap-0.5">
        <h2 id={TITLE_ID} className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("caption")}</p>
      </div>
      {groups.length === 0 ? (
        <p className="rounded-lg bg-inset p-4 text-body-sm text-fg-muted">{t("empty")}</p>
      ) : (
        <ul className="flex flex-col gap-2">
          {groups.map((group) => (
            <li key={group.id}>
              <Link
                href={{ pathname: "/uncovered", query: { group: group.id } }}
                className="flex items-baseline justify-between gap-3 rounded-lg bg-inset px-4 py-3 transition-colors duration-120 hover:bg-control"
              >
                <span lang={group.question_language} className="min-w-0 text-body-sm wrap-anywhere">
                  {group.question}
                </span>
                <span className="shrink-0 text-caption font-medium tabular-nums">
                  {t("times", { count: group.times })}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      )}
      <Link href="/uncovered" className={cx(buttonStyles({ variant: "secondary" }), "mt-auto self-start")}>
        {t("all")}
      </Link>
    </Card>
  );
}
