import { getTranslations } from "next-intl/server";
import { appIcons, buttonStyles, Card } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { DEMO_PATH } from "@/lib/site.constants";
import { SUGGESTIONS_ON_CARD } from "../demo.constants";
import type { DemoBusinessSlug } from "../demo.types";
import { BusinessAvatar } from "./BusinessAvatar";

type DocumentText = { format: string; name: string; about: string };

function isDocumentText(value: unknown): value is DocumentText {
  return (
    typeof value === "object" &&
    value !== null &&
    "format" in value &&
    typeof value.format === "string" &&
    "name" in value &&
    typeof value.name === "string" &&
    "about" in value &&
    typeof value.about === "string"
  );
}

// A demo business on the businesses' page (designs 2c and 2k): what it is, the
// documents its assistant knows, a few questions that open the chat and ask
// one, and the way into its chat, at the card's foot so the buttons of cards
// side by side line up.
export async function DemoBusinessCard({ business }: { business: DemoBusinessSlug }) {
  const t = await getTranslations("demo");
  const texts = await getTranslations(`demo.businesses.${business}`);
  const name = texts("name");
  // Lists in the messages: raw, since next-intl formats single texts only.
  const documents: unknown = texts.raw("documents");
  const suggestions: unknown = texts.raw("suggestions");
  const chatPath = `${DEMO_PATH}/${business}`;

  return (
    <Card aria-labelledby={`${business}-name`} className="flex min-w-0 flex-col gap-6 sm:p-7">
      <div className="flex items-center gap-4">
        <BusinessAvatar business={business} initials={texts("initials")} className="size-14 text-body" />
        <div className="flex min-w-0 flex-col gap-0.5">
          <h2 id={`${business}-name`} className="text-card-title sm:text-title">
            {name}
          </h2>
          <p className="text-body-sm text-fg-muted">{texts("kind")}</p>
        </div>
      </div>
      <p className="max-w-170 text-body-sm">{texts("about")}</p>
      <div className="flex flex-wrap gap-6">
        <div className="flex min-w-0 grow basis-75 flex-col gap-2.5">
          <h3 className="text-caption font-medium text-fg-muted">{t("selector.knows")}</h3>
          <ul className="flex flex-col gap-2">
            {(Array.isArray(documents) ? documents.filter(isDocumentText) : []).map((document) => (
              <li key={document.name} className="flex min-h-14 items-center gap-3 rounded-lg bg-control py-2 pr-3 pl-2">
                <span className="grid h-7 w-11 shrink-0 place-items-center rounded-sm bg-raised text-caption font-medium">
                  {document.format}
                </span>
                <span className="flex min-w-0 flex-col gap-0.5">
                  <span className="text-body-sm wrap-anywhere">{document.name}</span>
                  <span className="text-caption text-fg-muted">{document.about}</span>
                </span>
              </li>
            ))}
          </ul>
          <p className="text-caption text-fg-muted">{texts("documentsNote")}</p>
        </div>
        <div className="flex min-w-0 grow basis-65 flex-col gap-2.5">
          <h3 className="text-caption font-medium text-fg-muted">{t("suggestions.from")}</h3>
          <ul className="flex flex-col gap-2">
            {(Array.isArray(suggestions) ? suggestions : [])
              .filter((question): question is string => typeof question === "string")
              .slice(0, SUGGESTIONS_ON_CARD)
              .map((question) => (
                <li key={question}>
                  <Link
                    href={{ pathname: chatPath, query: { q: question } }}
                    className="flex min-h-11 items-center justify-between gap-3 rounded-full bg-control px-4 py-2.5 text-body-sm transition-colors duration-120 hover:bg-inset"
                  >
                    {question}
                    <appIcons.send size={16} aria-hidden className="shrink-0" />
                  </Link>
                </li>
              ))}
          </ul>
        </div>
      </div>
      <Link href={chatPath} className={cx(buttonStyles({ size: "lg" }), "mt-auto self-stretch sm:self-start")}>
        {t("chat.title", { business: name })}
        <appIcons.send size={18} aria-hidden />
      </Link>
    </Card>
  );
}
