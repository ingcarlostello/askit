import { SignIn } from "@clerk/nextjs";
import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { SIGN_IN_PATH } from "@/lib/auth/auth.constants";

type Props = PageProps<"/[locale]/sign-in/[[...sign-in]]">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "auth" });
  return { title: t("signInTitle") };
}

export default async function SignInPage({ params }: Props) {
  const { locale } = await params;
  return <SignIn path={`/${locale}${SIGN_IN_PATH}`} />;
}
