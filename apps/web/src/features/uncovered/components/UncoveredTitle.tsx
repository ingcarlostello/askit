import { getTranslations } from "next-intl/server";

// The page title: while the page loads, and above its cards.
export async function UncoveredTitle() {
  const t = await getTranslations("uncovered");
  return <h1 className="text-heading font-light sm:text-display">{t("title")}</h1>;
}
