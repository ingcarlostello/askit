import { notFound } from "next/navigation";
import { getLocale, getTranslations } from "next-intl/server";
import { LoadError } from "@/components/LoadError";
import { dashboardEntry } from "@/features/billing/billing.helpers";
import { getBillingStatus } from "@/features/billing/billing.service";
import { getTimeZone } from "@/lib/time-zone";
import { demoChatSearchSchema } from "../demo.schemas";
import { getDemo } from "../demo.service";
import type { DemoBusiness, DemoBusinessSlug } from "../demo.types";
import { DemoChat } from "./DemoChat";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

// The chat, read with the visitor's session (design 2c): the questions left
// today, and the business's texts in the page's language.
export async function DemoChatOverview({
  business,
  searchParams,
}: {
  business: DemoBusinessSlug;
  searchParams: SearchParams;
}) {
  const [result, timeZone, t, { q }, status] = await Promise.all([
    getDemo(),
    getTimeZone(),
    getTranslations("demo"),
    searchParams.then((params) => demoChatSearchSchema.parse(params)),
    getLocale().then(getBillingStatus),
  ]);
  if (!result.ok) return <LoadError message={t("loadError")} retryLabel={t("retry")} />;
  // Only a business marked as a demo in this environment's database is asked.
  if (!result.value.businesses.some(({ slug }) => slug === business)) notFound();

  const texts = await getTranslations(`demo.businesses.${business}`);
  // A list in the messages: raw, since next-intl formats single texts only.
  const suggestions: unknown = texts.raw("suggestions");
  const demoBusiness: DemoBusiness = {
    slug: business,
    name: texts("name"),
    initials: texts("initials"),
    description: texts("description"),
    greeting: texts("greeting"),
    welcome: texts("welcome"),
    documentsLanguage: texts("documentsLanguage"),
    suggestions: Array.isArray(suggestions)
      ? suggestions.filter((question): question is string => typeof question === "string")
      : [],
  };

  // Only one of its own suggestions: a link from anywhere else can't spend a question.
  const question = demoBusiness.suggestions.find((suggestion) => suggestion === q);

  return (
    <DemoChat
      business={demoBusiness}
      quota={result.value.quota}
      timeZone={timeZone}
      initialQuestion={question}
      // The day's limit offers Pro unless the plan says the account has a dashboard.
      entry={status.ok ? dashboardEntry(status.value) : { kind: "create" }}
    />
  );
}
