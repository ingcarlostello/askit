import { getLocale, getTranslations } from "next-intl/server";
import { LoadError } from "@/components/LoadError";
import { env } from "@/lib/env";
import { linkQr, linkUrl, shownUrl, widgetLinkNotice, widgetSnippet } from "../widget-link.helpers";
import { getAssistant, getWidgetAndLink, hasReadyDocuments, listSuggestedQuestions } from "../widget-link.service";
import { isLocalUrl, ownerGreeting } from "../widget-settings.helpers";
import { AppearanceCard } from "./AppearanceCard";
import { LinkCard } from "./LinkCard";
import { SaveBar, SaveCard } from "./SaveBar";
import { SitesCard } from "./SitesCard";
import { SnippetCard } from "./SnippetCard";
import { PreviewCard } from "./WidgetPreview";
import { WidgetLinkNotice } from "./WidgetLinkNotice";
import { WidgetLinkTitle } from "./WidgetLinkTitle";
import { WidgetSettingsForm } from "./WidgetSettingsForm";

// The section, read with the owner's session (design 2f): its notice, the
// Public link card and the widget's cards, or why they couldn't load. On a
// desktop the widget goes on the left, and on the right the link, the preview
// and «Guardar cambios», which stays in view; below it the link comes first,
// and «Guardar cambios» and the preview stay at the bottom of the screen. A
// demo business only gets its notice.
export async function WidgetLinkOverview() {
  const language = (await getLocale()) === "es" ? "es" : "en";
  // Not awaited: the model may write Askit's suggestions first, and only the
  // preview's questions wait for them.
  const questions = listSuggestedQuestions(language);
  const [result, hasDocuments, assistant, t, tSample] = await Promise.all([
    getWidgetAndLink(),
    hasReadyDocuments(),
    getAssistant(),
    getTranslations("widgetLink"),
    getTranslations("assistant.sample"),
  ]);
  if (!result.ok) {
    return (
      <div className="flex flex-col gap-3 sm:gap-7">
        <WidgetLinkTitle />
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      </div>
    );
  }

  const settings = result.value;
  const notice = widgetLinkNotice(settings, hasDocuments);
  const { address } = settings.link;
  const url = address === null ? null : linkUrl(env.NEXT_PUBLIC_APP_URL, address);
  const saved = url === null ? null : { url, shownUrl: shownUrl(url), qr: linkQr(url) };
  const name = assistant?.name ?? null;
  // What the widget's visitors get, in the dashboard's language.
  const greeting =
    (assistant && ownerGreeting(assistant, language)) ??
    (name === null ? tSample("greetingUnnamed") : tSample("greeting", { business: name }));
  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <WidgetLinkTitle />
      {notice && <WidgetLinkNotice notice={notice} />}
      {notice !== "demo" && (
        <WidgetSettingsForm
          saved={settings.widget}
          publicKey={settings.public_key}
          logoVersion={settings.logo_version}
          canPublish={settings.has_name}
          allowLocalSites={isLocalUrl(env.NEXT_PUBLIC_APP_URL)}
          preview={{ name, greeting, questions }}
        >
          <div className="flex flex-col gap-4 sm:gap-6 lg:flex-row-reverse">
            <div className="flex min-w-0 flex-col gap-4 sm:gap-6 lg:max-w-115 lg:grow-4 lg:basis-90">
              <LinkCard
                link={settings.link}
                addressPrefix={shownUrl(linkUrl(env.NEXT_PUBLIC_APP_URL, ""))}
                saved={saved}
                canPublish={settings.has_name}
              />
              <PreviewCard />
              <SaveCard />
            </div>
            <div className="flex min-w-0 flex-col gap-4 sm:gap-6 lg:grow-7 lg:basis-130 lg:self-start">
              <SnippetCard
                snippet={widgetSnippet(env.NEXT_PUBLIC_APP_URL, settings.public_key)}
                canPublish={settings.has_name}
              />
              <SitesCard />
              <AppearanceCard />
            </div>
          </div>
          <SaveBar />
        </WidgetSettingsForm>
      )}
    </div>
  );
}
