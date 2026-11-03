import { useTranslations } from "next-intl";
import { setRequestLocale } from "next-intl/server";
import { use } from "react";
import { LocaleSwitcher } from "@/components/LocaleSwitcher";
import { buttonStyles } from "@/components/ui";
import { Link } from "@/i18n/navigation";

export default function HomePage({ params }: PageProps<"/[locale]">) {
  const { locale } = use(params);
  setRequestLocale(locale);

  const t = useTranslations("HomePage");

  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-6 p-8 text-center">
      <LocaleSwitcher />
      <h1 className="text-display">{t("title")}</h1>
      <p className="max-w-md text-name font-light text-fg-muted">{t("tagline")}</p>
      <Link href="/design-system" className={buttonStyles({ variant: "secondary", on: "inset" })}>
        {t("designSystemLink")}
      </Link>
    </main>
  );
}
