import { SignUp } from "@clerk/nextjs";
import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { SIGN_UP_PATH } from "@/lib/auth/auth.constants";

type Props = PageProps<"/[locale]/sign-up/[[...sign-up]]">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "auth" });
  return { title: t("signUpTitle") };
}

// Invited owners land here from Clerk's invitation email (plan, Phase 4).
export default async function SignUpPage({ params }: Props) {
  const { locale } = await params;
  return <SignUp path={`/${locale}${SIGN_UP_PATH}`} />;
}
