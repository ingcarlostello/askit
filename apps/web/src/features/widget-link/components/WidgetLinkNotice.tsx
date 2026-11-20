import { getTranslations } from "next-intl/server";
import { appIcons, buttonStyles, Card, type AppIconName } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import type { WidgetLinkNotice as Notice } from "../widget-link.types";

const NOTICES = {
  noName: { icon: "business", href: "/assistant", isWarning: true },
  noDocuments: { icon: "documents", href: "/documents", isWarning: true },
  demo: { icon: "info", href: null, isWarning: false },
} as const satisfies Record<Notice, { icon: AppIconName; href: string | null; isWarning: boolean }>;

// Why the section can't publish yet, or what it will answer (design 2f), with
// the way to fix it: a name in Assistant, a ready document in Documents.
export async function WidgetLinkNotice({ notice }: { notice: Notice }) {
  const t = await getTranslations(`widgetLink.notices.${notice}`);
  const { icon, href, isWarning } = NOTICES[notice];
  const Icon = appIcons[icon];

  return (
    <Card role="status" className="flex flex-wrap items-center gap-4">
      <span className="grid size-12 shrink-0 place-items-center rounded-full bg-control">
        <Icon size={20} aria-hidden />
      </span>
      <div className="flex min-w-0 flex-1 basis-80 flex-col gap-1">
        <p className="flex items-start gap-2 font-medium">
          {isWarning && <span aria-hidden className="mt-2 size-2 shrink-0 rounded-full bg-warning" />}
          {t("title")}
        </p>
        <p className="text-body-sm text-fg-muted">{t("body")}</p>
      </div>
      {href && (
        <Link href={href} className={buttonStyles()}>
          {t("action")}
        </Link>
      )}
    </Card>
  );
}
