import type { Checklist } from "./overview.types";

// The setup steps (design 2i), each with its message key and the section
// where it's done.
export const CHECKLIST_STEPS = [
  { field: "has_ready_document", key: "readyDocument", href: "/documents" },
  { field: "has_name_and_greeting", key: "nameAndGreeting", href: "/assistant" },
  { field: "has_contact", key: "contact", href: "/assistant" },
  { field: "has_tested", key: "tested", href: "/test" },
  { field: "is_shared", key: "shared", href: "/widget" },
] as const satisfies readonly { field: keyof Checklist; key: string; href: string }[];

// How a question went: its message key and its dot, as Conversations shows it.
export const RESULTS = {
  answered: { key: "answered", dot: "bg-fg" },
  not_documented: { key: "notDocumented", dot: "bg-warning" },
  off_topic: { key: "offTopic", dot: "bg-neutral" },
} as const;
