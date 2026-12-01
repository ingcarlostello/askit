import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { CLIENT_NAMESPACES } from "./client-namespaces.constants";

const SRC = fileURLToPath(new URL("..", import.meta.url));
const MESSAGES_DIR = join(SRC, "..", "messages");

function messageNamespaces(locale: string): string[] {
  return Object.keys(JSON.parse(readFileSync(join(MESSAGES_DIR, `${locale}.json`), "utf8")));
}

function sourceFiles(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return sourceFiles(path);
    return /\.tsx?$/.test(entry.name) && !entry.name.includes(".test.") ? [path] : [];
  });
}

// The top-level namespaces a file reads with useTranslations("…"). A
// namespace built at run time (the shared chat's) isn't seen here.
function namespacesRead(file: string): string[] {
  const source = readFileSync(file, "utf8");
  return [...source.matchAll(/useTranslations\(["']([^"'.]+)/g)].map((match) => match[1]);
}

describe("CLIENT_NAMESPACES", () => {
  it.each(["en", "es"])("only names namespaces that exist in %s", (locale) => {
    const existing = messageNamespaces(locale);
    for (const namespace of Object.values(CLIENT_NAMESPACES).flat()) {
      expect(existing).toContain(namespace);
    }
  });

  // Each part's layout sends its list: a feature that read another namespace
  // in the browser would show message keys instead of text.
  it.each([
    [
      "dashboard",
      [
        "features/dashboard",
        "features/documents",
        "features/conversations",
        "features/assistant",
        "features/widget-link",
        "features/test-bot",
        "features/account",
        "components/chat",
        "components/theme",
      ],
    ],
    ["demo", ["features/demo", "components/chat", "components/theme"]],
    ["visitor", ["features/link", "features/widget", "components/visitor", "components/chat"]],
    ["landing", ["features/waitlist", "components/theme"]],
    ["legal", ["components/theme"]],
    ["auth", ["components/theme"]],
    ["designSystem", ["app/[locale]/design-system"]],
  ] as const)("covers what the %s's features read", (part, folders) => {
    const read = folders.flatMap((folder) => sourceFiles(join(SRC, folder)).flatMap(namespacesRead));

    expect(read.length).toBeGreaterThan(0);
    for (const namespace of read) {
      expect(CLIENT_NAMESPACES[part]).toContain(namespace);
    }
  });

  it("covers the error page, outside every part", () => {
    for (const namespace of namespacesRead(join(SRC, "app", "[locale]", "error.tsx"))) {
      expect(CLIENT_NAMESPACES.root).toContain(namespace);
    }
  });
});
