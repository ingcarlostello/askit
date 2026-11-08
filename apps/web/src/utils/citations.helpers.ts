import type { components } from "@/lib/api/schema";

// Where a passage is in its document, as the API sends it (rules, 7).
type BlockLocation = components["schemas"]["BlockLocation"];

export type QuoteParts = { before: string; quote: string; after: string };

// The passage around the sentence the answer relies on, to highlight it. The
// API sends the sentence exactly as it appears in the passage; null when
// there's nothing to highlight. Used by Test my bot and Conversations.
export function splitAroundQuote(content: string, quote: string | null): QuoteParts | null {
  if (!quote) return null;
  const start = content.indexOf(quote);
  if (start === -1) return null;
  return { before: content.slice(0, start), quote, after: content.slice(start + quote.length) };
}

// Where a passage is, as a key under citations.short or citations.long and
// its values; null for a whole document, which has no finer place.
export type LocationLabel = {
  key: "page" | "slide" | "row" | "sheetRow" | "section";
  values: Record<string, string | number>;
};

export function locationLabel(location: BlockLocation): LocationLabel | null {
  switch (location.kind) {
    case "page":
      return { key: "page", values: { page: location.page } };
    case "slide":
      return { key: "slide", values: { slide: location.slide } };
    case "row":
      return location.sheet
        ? { key: "sheetRow", values: { sheet: location.sheet, row: location.row } }
        : { key: "row", values: { row: location.row } };
    case "section":
      return { key: "section", values: { section: location.section } };
    case "document":
      return null;
  }
}
