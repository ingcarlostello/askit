import type { AskError, ChatState, ChatTurn, PassageLocation, TestAnswer } from "./test-bot.types";

// The API's error code as a key under testBot.errors.
export function askErrorKey(code: string): AskError {
  if (code === "UNAUTHORIZED") return "signedOut";
  if (code === "CONVERSATION_NOT_FOUND") return "conversationLost";
  return "failed";
}

export const EMPTY_CHAT: ChatState = { conversationId: null, turns: [] };

export type ChatAction =
  | { type: "asked"; id: string; question: string }
  | { type: "answered"; id: string; answer: TestAnswer }
  | { type: "failed"; id: string; error: AskError }
  | { type: "retried"; id: string }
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
    case "reset":
      return EMPTY_CHAT;
  }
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
