// The messages of these namespaces only, as the browser gets them (plan, 7i).
export function pickNamespaces<M extends Record<string, unknown>>(
  messages: M,
  namespaces: readonly string[],
): Partial<M> {
  return Object.fromEntries(
    Object.entries(messages).filter(([namespace]) => namespaces.includes(namespace)),
  ) as Partial<M>; // Safe: only M's own entries, each under its own key.
}
