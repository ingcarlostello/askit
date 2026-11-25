import { SignUp } from "@clerk/nextjs";
import type { Metadata } from "next";
import { getFormatter, getTranslations } from "next-intl/server";
import { z } from "zod";
import { appIcons } from "@/components/ui";
import { isProSignUp } from "@/features/billing/billing.helpers";
import { Link } from "@/i18n/navigation";
import { routing } from "@/i18n/routing";
import { SIGN_UP_PATH } from "@/lib/auth/auth.constants";
import { PRO_PLAN } from "@/lib/plan.constants";
import { DEMO_PATH } from "@/lib/site.constants";

type Props = PageProps<"/[locale]/sign-up/[[...sign-up]]">;

// Which intro shows comes from the address's redirect_url: a navigation here
// waits for the server's answer (ADR 0005).
export const instant = false;

// Where Clerk brings the new account back to; anything else is ignored.
const signUpSearchSchema = z.object({ redirect_url: z.string().optional().catch(undefined) });

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "auth" });
  return { title: t("signUpTitle") };
}

// Visitors who want the demo land here (design 2c), with why an account is
// asked for above Clerk's card; those on their way to Pro, with Pro's own
// intro and the demo as the other way (2g); invited owners from Clerk's
// invitation email.
export default async function SignUpPage({ params, searchParams }: Props) {
  const { locale } = await params;
  const { redirect_url: redirectUrl } = signUpSearchSchema.parse(await searchParams);
  const isPro = isProSignUp(redirectUrl, routing.locales);

  return (
    <div className="flex w-full flex-col items-center gap-6">
      {isPro ? <ProIntro locale={locale} /> : <DemoIntro locale={locale} />}
      <SignUp path={`/${locale}${SIGN_UP_PATH}`} />
      {isPro && <TryDemoFirst locale={locale} />}
    </div>
  );
}

async function DemoIntro({ locale }: { locale: string }) {
  const t = await getTranslations({ locale, namespace: "auth.signUpIntro" });

  return (
    <div className="flex max-w-110 flex-col items-center gap-2 text-center">
      <p className="flex items-center gap-1.5 text-caption text-fg-muted">
        <appIcons.test size={12} aria-hidden />
        {t("eyebrow")}
      </p>
      <h1 className="text-card-title font-light sm:text-title">{t("title")}</h1>
      <p className="text-body-sm text-fg-muted">{t("detail", { perDay: PRO_PLAN.demoQuestionsPerDay })}</p>
    </div>
  );
}

async function ProIntro({ locale }: { locale: string }) {
  const [t, format] = await Promise.all([
    getTranslations({ locale, namespace: "auth.signUpPro" }),
    getFormatter({ locale }),
  ]);
  const price = format.number(PRO_PLAN.priceMinor / 100, {
    style: "currency",
    currency: PRO_PLAN.currency,
    currencyDisplay: "code",
  });

  return (
    <div className="flex max-w-110 flex-col items-center gap-2 text-center">
      <p className="flex items-center gap-1.5 text-caption text-fg-muted">
        <appIcons.assistant size={12} aria-hidden />
        {t("eyebrow")}
      </p>
      <h1 className="text-card-title font-light sm:text-title">{t("title")}</h1>
      <p className="text-body-sm text-fg-muted">{t("detail", { price })}</p>
    </div>
  );
}

// Below Clerk's card: the demo, for whoever would rather try it first.
async function TryDemoFirst({ locale }: { locale: string }) {
  const t = await getTranslations({ locale, namespace: "auth.signUpPro" });

  return (
    <p className="text-center text-body-sm text-fg-muted">
      {t.rich("tryFirst", {
        demo: (chunks) => (
          <Link href={DEMO_PATH} className="text-fg underline underline-offset-2">
            {chunks}
          </Link>
        ),
      })}
    </p>
  );
}
