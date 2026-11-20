import { getTranslations } from "next-intl/server";
import { LoadError } from "@/components/LoadError";
import { env } from "@/lib/env";
import { linkQr, linkUrl, shownUrl, widgetLinkNotice, widgetSnippet } from "../widget-link.helpers";
import { getWidgetAndLink, hasReadyDocuments } from "../widget-link.service";
import { LinkCard } from "./LinkCard";
import { SnippetCard } from "./SnippetCard";
import { WidgetLinkNotice } from "./WidgetLinkNotice";
import { WidgetLinkTitle } from "./WidgetLinkTitle";

// The section, read with the owner's session (design 2f): its notice, the
// Public link card and the widget's card, or why they couldn't load. On a
// desktop the widget goes on the left and the link on the right; below it
// the link comes first. A demo business only gets its notice.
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
        <div className="flex flex-col gap-4 sm:gap-6 lg:flex-row-reverse lg:items-start">
          <div className="min-w-0 lg:sticky lg:top-4 lg:max-w-115 lg:grow-4 lg:basis-90">
            <LinkCard
              link={settings.link}
              addressPrefix={shownUrl(linkUrl(env.NEXT_PUBLIC_APP_URL, ""))}
              saved={saved}
              canPublish={settings.has_name}
            />
          </div>
          <div className="min-w-0 lg:grow-7 lg:basis-130">
            <SnippetCard
              snippet={widgetSnippet(env.NEXT_PUBLIC_APP_URL, settings.public_key)}
              canPublish={settings.has_name}
            />
          </div>
        </div>
      )}
    </div>
  );
}
