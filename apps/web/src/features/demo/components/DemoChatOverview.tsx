import { notFound } from "next/navigation";
import { getTranslations } from "next-intl/server";
import { LoadError } from "@/components/LoadError";
import { getTimeZone } from "@/lib/time-zone";
import { getDemo } from "../demo.service";
import type { DemoBusiness, DemoBusinessSlug } from "../demo.types";
import { DemoChat } from "./DemoChat";

// The chat, read with the visitor's session (design 2c): the questions left
// today, and the business's texts in the page's language.
export async function DemoChatOverview({ business }: { business: DemoBusinessSlug }) {
  const [result, timeZone, t] = await Promise.all([getDemo(), getTimeZone(), getTranslations("demo")]);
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

  return <DemoChat business={demoBusiness} quota={result.value.quota} timeZone={timeZone} />;
}
