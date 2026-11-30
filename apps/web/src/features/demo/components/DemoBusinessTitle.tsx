import { getTranslations } from "next-intl/server";
import { appIcons } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import type { DemoBusinessSlug } from "../demo.types";
import { BusinessAvatar } from "./BusinessAvatar";

// Above the chat (design 2c): the way back to the demo's businesses, and this
// one's name and kind.
export async function DemoBusinessTitle({ business }: { business: DemoBusinessSlug }) {
  const t = await getTranslations("demo");
  const name = t(`businesses.${business}.name`);

  return (
    <div className="flex flex-col gap-2">
      <nav aria-label={t("breadcrumb")} className="flex items-center gap-1.5 text-caption text-fg-muted">
        <Link href="/demo" className="inline-flex min-h-10 items-center gap-1 rounded-sm hover:text-fg">
          <appIcons.back size={14} aria-hidden />
          {t("title")}
        </Link>
        <span aria-hidden>/</span>
        <span aria-current="page">{name}</span>
      </nav>
      <div className="flex items-center gap-3 sm:gap-4">
        <BusinessAvatar
          business={business}
          initials={t(`businesses.${business}.initials`)}
          className="size-11 text-body-sm sm:size-14 sm:text-body"
        />
        <div className="flex min-w-0 flex-col gap-0.5">
          <h1 className="text-heading font-light sm:text-display">{name}</h1>
          <p className="text-body-sm text-fg-muted">{t(`businesses.${business}.kind`)}</p>
        </div>
      </div>
    </div>
  );
}
