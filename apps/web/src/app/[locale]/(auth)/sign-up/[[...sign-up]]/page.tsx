import { SignUp } from "@clerk/nextjs";
import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { appIcons } from "@/components/ui";
import { SIGN_UP_PATH } from "@/lib/auth/auth.constants";
import { PRO_PLAN } from "@/lib/plan.constants";

type Props = PageProps<"/[locale]/sign-up/[[...sign-up]]">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "auth" });
  return { title: t("signUpTitle") };
}

// Visitors who want the demo land here (design 2c), with why an account is
// asked for above Clerk's card; invited owners from Clerk's invitation email.
export default async function SignUpPage({ params }: Props) {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "auth.signUpIntro" });

  return (
    <div className="flex w-full flex-col items-center gap-6">
      <div className="flex max-w-110 flex-col items-center gap-2 text-center">
        <p className="flex items-center gap-1.5 text-caption text-fg-muted">
          <appIcons.test size={12} aria-hidden />
          {t("eyebrow")}
        </p>
        <h1 className="text-card-title font-light sm:text-title">{t("title")}</h1>
        <p className="text-body-sm text-fg-muted">
          {t("detail", { perDay: PRO_PLAN.demoQuestionsPerDay })}
        </p>
      </div>
      <SignUp path={`/${locale}${SIGN_UP_PATH}`} />
    </div>
  );
}
