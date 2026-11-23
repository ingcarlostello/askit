import type { Metadata } from "next";
import { hasLocale } from "next-intl";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { VisitorFrame } from "@/components/visitor/VisitorFrame";
import { LinkOverview } from "@/features/link/components/LinkOverview";
import { LinkSkeleton } from "@/features/link/components/LinkSkeleton";
import { linkPageState } from "@/features/link/link.helpers";
import { getLink } from "@/features/link/link.service";
import type { LinkLocale } from "@/features/link/link.types";
import { routing } from "@/i18n/routing";

type Props = PageProps<"/[locale]/c/[slug]">;

// The business comes from the URL, which a navigation's shared shell can't
// know: the page waits for the server's first answer, the skeleton, and the
// chat streams in after it, as in the demo (ADR 0005).
export const instant = false;

function localeOf(locale: string): LinkLocale {
  return hasLocale(routing.locales, locale) ? locale : routing.defaultLocale;
}

// Text only until 8.3 brings the business's logo and color: a shared link's
// preview shows "Chat with <business>" and one line (design 2e). The pages
// without a chat, an unknown address's soft 404 among them, stay out of search
// engines and never name the business.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale, slug } = await params;
  const t = await getTranslations({ locale, namespace: "link" });
  const result = await getLink(slug, localeOf(locale));
  if (!result.ok) {
    return { title: t(`${linkPageState(result.error.code)}.metaTitle`), robots: { index: false } };
  }
  const title = t("metaTitle", { business: result.value.name });
  const description = t("metaDescription");
  return { title, description, openGraph: { title, description } };
}

// Design 2e: a business's chat at askit.site/c/<address>, without an account.
export default async function LinkPage({ params }: Props) {
  const { locale, slug } = await params;
  setRequestLocale(locale);

  return (
    <VisitorFrame>
      <Suspense fallback={<LinkSkeleton />}>
        <LinkOverview slug={slug} locale={localeOf(locale)} />
      </Suspense>
    </VisitorFrame>
  );
}
