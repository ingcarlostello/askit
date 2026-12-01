// The message namespaces each part of the app reads in the browser (plan, 7i):
// its layout sends only these, not the whole file for the language. A nested
// provider replaces the one above it, so each list holds everything its part's
// client components read. Server components read all messages on the server.
export const CLIENT_NAMESPACES = {
  // [locale]/error.tsx, the only client component outside the parts below.
  root: ["errorPages"],
  landing: ["LocaleSwitcher", "themeToggle", "waitlist"],
  legal: ["LocaleSwitcher", "themeToggle"],
  auth: ["LocaleSwitcher", "themeToggle"],
  // The shared chat reads testBot.* and citations; the header's switchers,
  // LocaleSwitcher and themeToggle.
  dashboard: [
    "LocaleSwitcher",
    "themeToggle",
    "dashboard",
    "documents",
    "conversations",
    "assistant",
    "widgetLink",
    "testBot",
    "citations",
    "uncovered",
    "account",
  ],
  // The shared chat reads demo.* and citations; /pro and its setup read pro.*.
  demo: ["LocaleSwitcher", "themeToggle", "demo", "citations", "pro"],
  // A business's public link (plan, 8.2): the shared chat reads link.* and citations.
  visitor: ["LocaleSwitcher", "link", "citations"],
  designSystem: ["LocaleSwitcher", "DesignSystem"],
} as const satisfies Record<string, readonly string[]>;
