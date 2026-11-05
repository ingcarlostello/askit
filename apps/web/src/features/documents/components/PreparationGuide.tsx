import { getTranslations } from "next-intl/server";
import { appIcons, StatusBadge } from "@/components/ui";
import { GUIDE_ITEMS } from "../documents.constants";

// "How to prepare your documents", from best to worst (plan, 5.4).
export async function PreparationGuide() {
  const t = await getTranslations("documents.guide");
  const Chevron = appIcons.chevron;

  return (
    <details open className="smooth-details group border-t border-separator pt-1">
      <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3 rounded-md text-body [&::-webkit-details-marker]:hidden">
        {t("title")}
        <Chevron size={18} aria-hidden className="shrink-0 transition-transform duration-200 group-open:rotate-180" />
      </summary>
      <div className="flex flex-col gap-3 pt-1">
        <p className="text-label text-fg-muted">{t("intro")}</p>
        <ol className="flex flex-col gap-3">
          {GUIDE_ITEMS.map((item, index) => (
            <li key={item} className="flex items-start gap-3">
              <span aria-hidden className="grid size-7 shrink-0 place-items-center rounded-full bg-control text-label font-medium">
                {index + 1}
              </span>
              <div className="flex min-w-0 flex-col gap-0.5">
                <span className="flex flex-wrap items-center gap-x-2 gap-y-1 text-body-sm font-medium">
                  {t(`items.${item}.name`)}
                  {item === "scanned" && <StatusBadge status="error">{t("cantRead")}</StatusBadge>}
                </span>
                <span className="text-label text-fg-muted">{t(`items.${item}.why`)}</span>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </details>
  );
}
