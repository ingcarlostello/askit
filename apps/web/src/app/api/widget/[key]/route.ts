import type { NextRequest } from "next/server";
import { hasLocale } from "next-intl";
import { getTranslations } from "next-intl/server";
import { WIDGET_KEY_PATTERN } from "@/features/widget/widget.constants";
import { embedRefusal, embedSite } from "@/features/widget/widget.helpers";
import { getWidgetFrame } from "@/features/widget/widget.service";
import type { BubbleConfig } from "@/features/widget/widget.types";
import { routing } from "@/i18n/routing";

// A visitor's browser keeps the answer a minute: a page that reloads doesn't
// ask again, and a change to the business's sites reaches it soon.
const CONFIG_CACHE = "private, max-age=60";

function refused(status: number): Response {
  return new Response(null, { status, headers: { "Cache-Control": "no-store", Vary: "Origin" } });
}

// What the widget's loader needs to draw its bubble on a business's site
// (plan, 8.3g; ADR 0009), in the visitor's language. Only for a page on a site
// of the business's list, by the Origin its browser sends, which no script on
// the page can change, and readable only there (CORS). Anything else gets no
// body and no CORS header, and the loader draws nothing. askit.site's own
// landing asks from the same origin, whose GET carries no Origin: there the
// browser's Sec-Fetch-Site, which no script can set either, names it.
export async function GET(request: NextRequest, { params }: RouteContext<"/api/widget/[key]">) {
  const { key } = await params;
  const isSameOrigin = request.headers.get("sec-fetch-site") === "same-origin";
  const origin = request.headers.get("origin") ?? (isSameOrigin ? request.nextUrl.origin : null);
  const site = embedSite(null, origin);
  if (site === null) return refused(403);
  if (!WIDGET_KEY_PATTERN.test(key)) return refused(404);
  const frame = await getWidgetFrame(key);
  const refusal = embedRefusal(frame, site);
  if (refusal !== null || !frame.ok) return refused(refusal ?? 503);

  const requested = request.nextUrl.searchParams.get("locale");
  const locale = hasLocale(routing.locales, requested) ? requested : routing.defaultLocale;
  const t = await getTranslations({ locale, namespace: "widget" });
  const { name, color, position } = frame.value;
  const values = { business: name };
  const config: BubbleConfig = {
    name,
    color,
    position,
    texts: {
      open: t("bubble.open", values),
      openUnread: t("bubble.openUnread", values),
      close: t("bubble.close"),
      window: t("window", values),
      failedTitle: t("openFailed.title"),
      failedDetail: t("openFailed.detail"),
      dismiss: t("openFailed.close"),
      retry: t("openFailed.retry"),
    },
  };
  return Response.json(config, {
    headers: { "Access-Control-Allow-Origin": site, Vary: "Origin", "Cache-Control": CONFIG_CACHE },
  });
}
