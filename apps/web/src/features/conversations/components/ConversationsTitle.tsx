import { getTranslations } from "next-intl/server";
import { cx } from "@/lib/cx";

// The page title: while the page loads, and above the list. On a phone it
// gives way to the way back when a conversation is open.
export async function ConversationsTitle({ className }: { className?: string }) {
  const t = await getTranslations("conversations");
  return <h1 className={cx("text-heading font-light sm:text-display", className)}>{t("title")}</h1>;
}
