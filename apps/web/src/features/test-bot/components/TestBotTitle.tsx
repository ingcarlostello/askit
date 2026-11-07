import { getTranslations } from "next-intl/server";

// The page title on its own: while the page loads, and above the chat.
export async function TestBotTitle() {
  const t = await getTranslations("testBot");
  return <h1 className="text-heading font-light sm:text-display">{t("title")}</h1>;
}
