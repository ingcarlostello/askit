import { getTranslations } from "next-intl/server";
import { StatusScreen } from "@/components/StatusScreen";
import { buttonStyles } from "@/components/ui";
import { Link } from "@/i18n/navigation";

// The 404 in the page's language: an address no page answers, or a page that
// says it doesn't exist (a demo business the web doesn't know, say). Its title
// is a React <title>: a not-found below the app's root takes no metadata.
export default async function NotFoundPage() {
  const t = await getTranslations("errorPages.notFound");

  return (
    <>
      <title>{t("metaTitle")}</title>
      <StatusScreen
        title={t("title")}
        detail={t("detail")}
        actions={
          <Link href="/" className={buttonStyles()}>
            {t("home")}
          </Link>
        }
      />
    </>
  );
}
