import { VisitorState } from "@/components/visitor/VisitorState";
import { linkPageState } from "../link.helpers";
import { getLink } from "../link.service";
import type { LinkLocale } from "../link.types";
import { LinkChat } from "./LinkChat";

// A link's chat, read from the API without a session (ADR 0008), or what the
// page shows instead: not found, not available, or a load error (design 2e).
export async function LinkOverview({ slug, locale }: { slug: string; locale: LinkLocale }) {
  const result = await getLink(slug, locale);
  if (!result.ok) return <VisitorState state={linkPageState(result.error.code)} />;
  return <LinkChat slug={slug} page={result.value} />;
}
