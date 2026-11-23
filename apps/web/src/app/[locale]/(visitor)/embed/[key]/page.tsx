import type { Metadata } from "next";
import { hasLocale } from "next-intl";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { VisitorFrame } from "@/components/visitor/VisitorFrame";
import { WidgetOverview } from "@/features/widget/components/WidgetOverview";
import { WidgetSkeleton } from "@/features/widget/components/WidgetSkeleton";
import { siteParam, widgetPageState } from "@/features/widget/widget.helpers";
import { getWidget } from "@/features/widget/widget.service";
import type { WidgetLocale } from "@/features/widget/widget.types";
import { routing } from "@/i18n/routing";

type Props = PageProps<"/[locale]/embed/[key]">;

// The business comes from the URL, as on its link: the window waits for the
// server's first answer, the skeleton, and its content streams in after it.
export const instant = false;

function localeOf(locale: string): WidgetLocale {
  return hasLocale(routing.locales, locale) ? locale : routing.defaultLocale;
}

// The window lives inside other sites' pages: never in search engines.
export async function generateMetadata({ params, searchParams }: Props): Promise<Metadata> {
  const { locale, key } = await params;
  const { site } = await searchParams;
  const t = await getTranslations({ locale, namespace: "link" });
  const result = await getWidget(key, localeOf(locale), siteParam(site));
  const title = result.ok
    ? t("metaTitle", { business: result.value.name })
    : t(`${widgetPageState(result.error.code)}.metaTitle`);
  return { title, robots: { index: false, follow: false } };
}

// Design 2f: a business's widget, inside a frame on its own site. src/proxy.ts
// lets it load only there (ADR 0009).
export default async function EmbedPage({ params, searchParams }: Props) {
  const { locale, key } = await params;
  setRequestLocale(locale);

  return (
    <VisitorFrame>
      <Suspense fallback={<WidgetSkeleton />}>
        <WidgetOverview widgetKey={key} locale={localeOf(locale)} searchParams={searchParams} />
      </Suspense>
    </VisitorFrame>
  );
}
