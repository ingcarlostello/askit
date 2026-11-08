import { getTranslations } from "next-intl/server";

// The page title, outside the part that waits for the API.
export async function ConversationsTitle() {
  const t = await getTranslations("conversations");
  return <h1 className="text-heading font-light sm:text-display">{t("title")}</h1>;
}
