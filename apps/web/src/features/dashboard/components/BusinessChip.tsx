import { getTranslations } from "next-intl/server";
import { appIcons } from "@/components/ui";
import { cx } from "@/lib/cx";
import { initialsOf } from "@/utils/initials.utils";
import { getMyBusiness } from "../dashboard.service";

// The business the dashboard is for, beside the account menu (design 2d): its
// initials and name as the Assistant saved them, or "Your business" until it
// has one. Nothing if it couldn't be read: each page says what it couldn't load.
// A long name is cut; the tooltip has all of it.
export async function BusinessChip() {
  const [business, t] = await Promise.all([getMyBusiness(), getTranslations("dashboard.chip")]);
  if (!business.ok) return null;
  const { name } = business.value;

  return (
    <p
      title={name ?? undefined}
      className="flex h-9 max-w-37.5 min-w-0 items-center gap-2 rounded-full bg-control pr-3.5 pl-1 text-body-sm sm:h-11 sm:max-w-70 sm:pl-1.5"
    >
      <span
        aria-hidden
        className="grid size-7 shrink-0 place-items-center rounded-full bg-card text-caption font-medium sm:size-8"
      >
        {name ? initialsOf(name) : <appIcons.business size={16} />}
      </span>
      <span className="sr-only">{t("label")} </span>
      <span className={cx("truncate", !name && "text-fg-muted")}>{name ?? t("unnamed")}</span>
    </p>
  );
}
