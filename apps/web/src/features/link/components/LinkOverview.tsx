import { VisitorChat } from "@/components/visitor/VisitorChat";
import { VisitorState } from "@/components/visitor/VisitorState";
import { askLinkQuestionAction } from "../actions/ask-link-question.action";
import { linkPageState } from "../link.helpers";
import { getLink } from "../link.service";
import type { LinkLocale } from "../link.types";

// A link's chat, read from the API without a session (ADR 0008), or what the
// page shows instead: not found, not available, or a load error (design 2e).
// The visitors' chat asks through the link's action, bound to its address.
export async function LinkOverview({ slug, locale }: { slug: string; locale: LinkLocale }) {
  const result = await getLink(slug, locale);
  if (!result.ok) return <VisitorState state={linkPageState(result.error.code)} />;
  return <VisitorChat page={result.value} ask={askLinkQuestionAction.bind(null, slug)} />;
}
