import { VisitorState } from "@/components/visitor/VisitorState";
import { siteParam, widgetPageState } from "../widget.helpers";
import { getWidget } from "../widget.service";
import type { WidgetLocale } from "../widget.types";
import { WidgetChat } from "./WidgetChat";

type WidgetOverviewProps = {
  widgetKey: string;
  locale: WidgetLocale;
  // The window's query: ?site=, the site it opened on, which src/proxy.ts checked.
  searchParams: Promise<Record<string, string | string[] | undefined>>;
};

// A widget's window, read from the API through askit.site's server (ADR 0009),
// or what it shows instead: not found, not available, or a load error.
export async function WidgetOverview({ widgetKey, locale, searchParams }: WidgetOverviewProps) {
  const site = siteParam((await searchParams).site);
  const result = await getWidget(widgetKey, locale, site);
  if (!result.ok) return <VisitorState state={widgetPageState(result.error.code)} />;
  return <WidgetChat widgetKey={widgetKey} site={site} page={result.value} />;
}
