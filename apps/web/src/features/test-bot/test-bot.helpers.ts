import type {
  AnswerMode,
  AskError,
  ChatState,
  ChatTurn,
  Passage,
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
  | { type: "asked"; id: string; question: string; mode: AnswerMode }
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
        turns: [
          ...state.turns,
          { id: action.id, question: action.question, mode: action.mode, status: "pending" },
        ],
      };
    case "answered":
      return {
        ...state,
        // Every answer names its conversation: the next question continues it.
        conversationId: action.answer.conversation_id,
        // A panel showing an earlier answer moves on to this one; an empty one stays empty.
        sources: state.sources && { turnId: action.id, open: null },
        turns: update(state.turns, action.id, ({ id, question, mode }) => ({
          id,
          question,
          mode,
          status: "answered",
          answer: action.answer,
        })),
      };
    case "failed":
      return {
        ...state,
        // A conversation that's gone can't be continued: trying again starts a new one.
        conversationId: action.error === "conversationLost" ? null : state.conversationId,
        turns: update(state.turns, action.id, ({ id, question, mode }) => ({
          id,
          question,
          mode,
          status: "failed",
          error: action.error,
        })),
      };
    case "retried":
      return {
        ...state,
        // Asked again the way it was first asked, whatever the mode is now.
        turns: update(state.turns, action.id, ({ id, question, mode }) => ({
          id,
          question,
          mode,
          status: "pending",
        })),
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

// The suggested questions this chat hasn't asked yet, in their order: one
// asked, by a click or typed, leaves the list until "New chat".
export function unaskedSuggestions(suggestions: readonly string[], turns: readonly ChatTurn[]): string[] {
  const asked = new Set(turns.map(({ question }) => question));
  return suggestions.filter((question) => !asked.has(question));
}

// The passages as the panel lists them: the cited ones first, each group by
// relevance, as the search returned them. Each keeps its place among those
// found, which is how a chip opens it.
export function citedFirst(passages: readonly Passage[]): { passage: Passage; index: number }[] {
  return passages
    .map((passage, index) => ({ passage, index }))
    .sort((a, b) => Number(b.passage.cited) - Number(a.passage.cited));
}

// What the sources panel shows; null until a source is clicked.
export function sourcesView({ turns, sources }: ChatState): SourcesView | null {
  if (!sources) return null;
  const turn = turns.find((candidate) => candidate.id === sources.turnId);
  if (turn?.status !== "answered") return null;
  return {
    question: turn.question,
    answerable: turn.answer.answerable,
    isCompared: turn.answer.without_documents !== null,
    passages: turn.answer.passages,
    open: sources.open,
  };
}

const MICRO_PER_USD = 1_000_000;

// An answer's cost in the user's language, from the integer micro-USD the API
// stores (rules, 14): "USD 0.00014", "0,000040 USD". Always two significant
// digits, since most answers cost a hundredth of a cent and two costs side by
// side must compare at a glance; an answer with no model call is just zero.
// The amount reaches Intl as an exact decimal string, never a binary float.
export function formatUsdCost(microUsd: number, locale: string): string {
  const dollars = Math.trunc(microUsd / MICRO_PER_USD);
  const micros = String(microUsd % MICRO_PER_USD).padStart(6, "0");
  // Safe: an integer, a dot and six digits is a decimal numeric literal.
  const amount = `${dollars}.${micros}` as Intl.StringNumericLiteral;
  const digits =
    microUsd === 0
      ? { minimumFractionDigits: 0, maximumFractionDigits: 0 }
      : { minimumSignificantDigits: 2, maximumSignificantDigits: 2 };
  return new Intl.NumberFormat(locale, {
    style: "currency",
    currency: "USD",
    currencyDisplay: "code",
    ...digits,
  }).format(amount);
}
