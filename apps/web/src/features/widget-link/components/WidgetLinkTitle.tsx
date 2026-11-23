import { getTranslations } from "next-intl/server";

// The page title on its own: while the page loads, and when it can't load.
export async function WidgetLinkTitle() {
  const t = await getTranslations("widgetLink");
  return <h1 className="text-heading font-light sm:text-display">{t("title")}</h1>;
}
