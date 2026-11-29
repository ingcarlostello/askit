import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { AccountHome } from "@/features/account/components/AccountHome";
import { AccountSkeleton } from "@/features/account/components/AccountSkeleton";
import { AccountTitle } from "@/features/account/components/AccountTitle";

type Props = PageProps<"/[locale]/account">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "account" });
  return { title: t("metaTitle") };
}

// Design 2j, among the tools. Open in the limited dashboard too, like Billing,
// so a lapsed account still reaches its settings, its data and its deletion.
export default async function AccountPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <AccountTitle />
          <AccountSkeleton />
        </div>
      }
    >
      <AccountHome />
    </Suspense>
  );
}
