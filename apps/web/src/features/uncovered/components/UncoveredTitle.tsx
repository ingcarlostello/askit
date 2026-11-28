import { getTranslations } from "next-intl/server";
import { cx } from "@/lib/cx";

// The page title: while the page loads, and above its cards. On a phone it
// gives way to the way back when a group is open.
export async function UncoveredTitle({ className }: { className?: string }) {
  const t = await getTranslations("uncovered");
  return <h1 className={cx("text-heading font-light sm:text-display", className)}>{t("title")}</h1>;
}
