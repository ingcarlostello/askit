import type { CSSProperties } from "react";
import type { ApiError } from "@/lib/api/errors";
import { isHexColor, readableOn } from "@/utils/color.utils";
import { LOW_QUESTIONS_LEFT } from "./chat.constants";
import type {
  AnswerMode,
  AskError,
  ChatAnswer,
  ClosingError,
  ChatPassage,
  ChatQuota,
  ChatState,
  ChatTurn,
  SourcesView,
} from "./chat.types";

// The send button's colors: the dark one, or on a business's chat for its
// visitors its own color (designs 2e and 2f), through the business token, with
// a black or white icon. A value that isn't "#rrggbb" keeps the token's lime.
export function sendButtonColors(businessColor: string | undefined): {
  className: string;
  style?: CSSProperties;
} {
  if (businessColor === undefined) return { className: "bg-inverse text-on-inverse" };
  if (!isHexColor(businessColor)) return { className: "bg-business text-black" };
  const icon = readableOn(businessColor) === "black" ? "text-black" : "text-white";
  // Safe: CSSProperties has no custom properties; --business-color is what
  // bg-business reads (globals.css), and the value was checked just above.
  return { className: `bg-business ${icon}`, style: { "--business-color": businessColor } as CSSProperties };
}

// Few enough questions left to warn (design 2c). None left is the limit instead.
export function isLowOnQuestions(left: number): boolean {
  return left > 0 && left <= LOW_QUESTIONS_LEFT;
}

// The day's questions once its reset (00:00 UTC) has passed: all of them, until
// the next one. The next answer brings the API's own count.
export function quotaAfterReset(quota: ChatQuota): ChatQuota {
  const nextReset = new Date(quota.resets_at);
  nextReset.setUTCDate(nextReset.getUTCDate() + 1);
  return {
    ...quota,
    questions_left: quota.questions_per_day,
    resets_at: nextReset.toISOString(),
  };
}

// The API's error code as a key under <namespace>.errors. The web's server
// calls the API, so even a network error there is on Askit's side: "failed".
export function askErrorKey(code: string): AskError {
  if (code === "UNAUTHORIZED") return "signedOut";
  if (code === "CONVERSATION_NOT_FOUND") return "conversationLost";
  return "failed";
}

// When the chat opens again, if the API's error is the spam guard's pause
// (plan, 10.3): its UTC time. Null for any other error, or one without a time.
export function spamPauseEnd(error: ApiError): string | null {
  if (error.code !== "SPAM_BLOCKED") return null;
  const until = error.params?.blocked_until;
  return typeof until === "string" && !Number.isNaN(Date.parse(until)) ? until : null;
}

// When the question's server action couldn't run at all. The browser being
// offline is the one sure sign that the person's connection is the cause; an
// online browser may still lack internet, but then it's more likely Askit's
// side (a new deploy, say).
export function askErrorWhenActionThrows(isOnline: boolean): AskError {
  return isOnline ? "failed" : "network";
}

// Whether a question's error closes a visitor's chat (ClosingError).
export function closesChat(error: AskError): error is ClosingError {
  return error === "unavailable" || error === "sessionExpired" || error === "siteNotAllowed";
}

// Whether trying a question again can help: not for someone signed out, who
// has to reload and sign in, nor past the day's limit, nor in a visitor's
// chat that closed.
export function canRetry(error: AskError): boolean {
  return error !== "signedOut" && error !== "limitReached" && !closesChat(error);
}

export const EMPTY_CHAT: ChatState<never> = { conversationId: null, turns: [], sources: null };

export type ChatAction<A extends ChatAnswer> =
  | { type: "asked"; id: string; question: string; mode: AnswerMode }
  // passagesOnRefusal: false where a refusal doesn't offer its passages (the link, design 2e).
  | { type: "answered"; id: string; answer: A; passagesOnRefusal?: boolean }
  | { type: "failed"; id: string; error: AskError }
  | { type: "retried"; id: string }
  | { type: "sourcesShown"; turnId: string; open: number | null }
  | { type: "passageToggled"; index: number }
  | { type: "sourcesClosed" }
  | { type: "reset" };

function update<A extends ChatAnswer>(
  turns: ChatTurn<A>[],
  id: string,
  next: (turn: ChatTurn<A>) => ChatTurn<A>,
): ChatTurn<A>[] {
  return turns.map((turn) => (turn.id === id ? next(turn) : turn));
}

// A chat's state after each step of a question.
export function chatReducer<A extends ChatAnswer>(state: ChatState<A>, action: ChatAction<A>): ChatState<A> {
  switch (action.type) {
    case "asked":
      return {
        ...state,
        turns: [
          ...state.turns,
          { id: action.id, question: action.question, mode: action.mode, status: "pending" },
        ],
      };
    case "answered": {
      // Where refusals don't offer their passages, sources only show under an
      // answer that cites one, so only such an answer takes the panel.
      const takesPanel =
        (action.passagesOnRefusal ?? true) || action.answer.passages.some(({ cited }) => cited);
      return {
        ...state,
        // Every answer names its conversation: the next question continues it.
        conversationId: action.answer.conversation_id,
        // A panel showing an earlier answer moves on to this one; an empty one stays empty.
        sources: state.sources && takesPanel ? { turnId: action.id, open: null } : state.sources,
        turns: update(state.turns, action.id, ({ id, question, mode }) => ({
          id,
          question,
          mode,
          status: "answered",
          answer: action.answer,
        })),
      };
    }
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

// The passages as the panel lists them: the cited ones first, each group in
// the order the search returned them. Each keeps its place among those found,
// which is how a chip opens it.
export function citedFirst(passages: readonly ChatPassage[]): { passage: ChatPassage; index: number }[] {
  return passages
    .map((passage, index) => ({ passage, index }))
    .sort((a, b) => Number(b.passage.cited) - Number(a.passage.cited));
}

// What the sources panel shows; null until a source is clicked.
export function sourcesView<A extends ChatAnswer>({ turns, sources }: ChatState<A>): SourcesView | null {
  if (!sources) return null;
  const turn = turns.find((candidate) => candidate.id === sources.turnId);
  if (turn?.status !== "answered") return null;
  return {
    question: turn.question,
    answerable: turn.answer.answerable,
    isCompared: turn.answer.without_documents != null,
    passages: turn.answer.passages,
    open: sources.open,
  };
}
