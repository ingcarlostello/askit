import { getTranslations } from "next-intl/server";
import { appIcons } from "@/components/ui";

// The businesses' page's heading (design 2c): on its own while the page loads.
export async function DemoBusinessesTitle() {
  const t = await getTranslations("demo.selector");

  return (
    <div className="flex min-w-0 flex-1 basis-130 flex-col gap-2">
      <p className="flex items-center gap-1.5 text-caption text-fg-muted">
        <appIcons.test size={12} aria-hidden />
        {t("eyebrow")}
      </p>
      <h1 className="text-heading font-light sm:text-display">{t("title")}</h1>
      <p className="max-w-155 text-body text-fg-muted">{t("detail")}</p>
    </div>
  );
}
