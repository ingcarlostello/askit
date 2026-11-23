import { getTranslations } from "next-intl/server";
import { LoadError } from "@/components/LoadError";
import { env } from "@/lib/env";
import { linkQr, linkUrl, shownUrl, widgetLinkNotice, widgetSnippet } from "../widget-link.helpers";
import { getWidgetAndLink, hasReadyDocuments } from "../widget-link.service";
import { isLocalUrl } from "../widget-settings.helpers";
import { AppearanceCard } from "./AppearanceCard";
import { LinkCard } from "./LinkCard";
import { SaveBar, SaveCard } from "./SaveBar";
import { SitesCard } from "./SitesCard";
import { SnippetCard } from "./SnippetCard";
import { WidgetLinkNotice } from "./WidgetLinkNotice";
import { WidgetLinkTitle } from "./WidgetLinkTitle";
import { WidgetSettingsForm } from "./WidgetSettingsForm";

// The section, read with the owner's session (design 2f): its notice, the
// Public link card and the widget's cards, or why they couldn't load. On a
// desktop the widget goes on the left, and the link on the right with
// «Guardar cambios» under it; below it the link comes first, and «Guardar
// cambios» stays at the bottom of the screen. A demo business only gets its
// notice.
export async function WidgetLinkOverview() {
  const [result, hasDocuments, t] = await Promise.all([
    getWidgetAndLink(),
    hasReadyDocuments(),
    getTranslations("widgetLink"),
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
        >
          <div className="flex flex-col gap-4 sm:gap-6 lg:flex-row-reverse lg:items-start">
            <div className="flex min-w-0 flex-col gap-4 sm:gap-6 lg:sticky lg:top-4 lg:max-w-115 lg:grow-4 lg:basis-90">
              <LinkCard
                link={settings.link}
                addressPrefix={shownUrl(linkUrl(env.NEXT_PUBLIC_APP_URL, ""))}
                saved={saved}
                canPublish={settings.has_name}
              />
              <SaveCard />
            </div>
            <div className="flex min-w-0 flex-col gap-4 sm:gap-6 lg:grow-7 lg:basis-130">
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
