import type {
  AskError,
  ChatState,
  ChatTurn,
  PassageLocation,
  SourcesView,
  TestAnswer,
} from "./test-bot.types";

// The API's error code as a key under testBot.errors. The web's server calls
// the API, so even a network error there is on Askit's side: "failed".
export function askErrorKey(code: string): AskError {
  if (code === "UNAUTHORIZED") return "signedOut";
  if (code === "CONVERSATION_NOT_FOUND") return "conversationLost";
  return "failed";
}

// When the question's server action couldn't run at all. The browser being
// offline is the one sure sign that the owner's connection is the cause; an
// online browser may still lack internet, but then it's more likely Askit's
// side (a new deploy, say).
export function askErrorWhenActionThrows(isOnline: boolean): AskError {
  return isOnline ? "failed" : "network";
}

export const EMPTY_CHAT: ChatState = { conversationId: null, turns: [], sources: null };

export type ChatAction =
  | { type: "asked"; id: string; question: string }
  | { type: "answered"; id: string; answer: TestAnswer }
  | { type: "failed"; id: string; error: AskError }
  | { type: "retried"; id: string }
  | { type: "sourcesShown"; turnId: string; open: number | null }
  | { type: "passageToggled"; index: number }
  | { type: "sourcesClosed" }
  | { type: "reset" };

function update(turns: ChatTurn[], id: string, next: (turn: ChatTurn) => ChatTurn): ChatTurn[] {
  return turns.map((turn) => (turn.id === id ? next(turn) : turn));
}

// The test chat's state after each step of a question.
export function chatReducer(state: ChatState, action: ChatAction): ChatState {
  switch (action.type) {
    case "asked":
      return {
        ...state,
        turns: [...state.turns, { id: action.id, question: action.question, status: "pending" }],
      };
    case "answered":
      return {
        ...state,
        // Every answer names its conversation: the next question continues it.
        conversationId: action.answer.conversation_id,
        turns: update(state.turns, action.id, ({ id, question }) => ({
          id,
          question,
          status: "answered",
          answer: action.answer,
        })),
      };
    case "failed":
      return {
        ...state,
        // A conversation that's gone can't be continued: trying again starts a new one.
        conversationId: action.error === "conversationLost" ? null : state.conversationId,
        turns: update(state.turns, action.id, ({ id, question }) => ({
          id,
          question,
          status: "failed",
          error: action.error,
        })),
      };
    case "retried":
      return {
        ...state,
        turns: update(state.turns, action.id, ({ id, question }) => ({ id, question, status: "pending" })),
      };
    case "sourcesShown":
      return { ...state, sources: { turnId: action.turnId, open: action.open } };
    case "passageToggled":
      if (!state.sources) return state;
      // One passage open at a time; clicking the open one closes it.
      return {
        ...state,
        sources: {
          ...state.sources,
          open: state.sources.open === action.index ? null : action.index,
        },
      };
    case "sourcesClosed":
      return state.sources ? { ...state, sources: null } : state;
    case "reset":
      return EMPTY_CHAT;
  }
}

// What the sources panel shows; null until a source is clicked.
export function sourcesView({ turns, sources }: ChatState): SourcesView | null {
  if (!sources) return null;
  const turn = turns.find((candidate) => candidate.id === sources.turnId);
  if (turn?.status !== "answered") return null;
  return {
    question: turn.question,
    answerable: turn.answer.answerable,
    passages: turn.answer.passages,
    open: sources.open,
  };
}

export type QuoteParts = { before: string; quote: string; after: string };

// The passage around the sentence the answer relies on, to highlight it. The
// API sends the sentence exactly as it appears in the passage; null when
// there's nothing to highlight.
export function splitAroundQuote(content: string, quote: string | null): QuoteParts | null {
  if (!quote) return null;
  const start = content.indexOf(quote);
  if (start === -1) return null;
  return { before: content.slice(0, start), quote, after: content.slice(start + quote.length) };
}

// Where a passage is, as a key under testBot.location and its values; null
// for a whole document, which has no finer place.
export type LocationLabel = {
  key: "page" | "slide" | "row" | "sheetRow" | "section";
  values: Record<string, string | number>;
};

export function locationLabel(location: PassageLocation): LocationLabel | null {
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
