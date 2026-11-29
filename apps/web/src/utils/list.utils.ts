// A list's first, middle and last items, such as a chart's ticks.
export function firstMiddleLast<T>(items: readonly T[]): T[] {
  if (items.length === 0) return [];
  return [items[0], items[Math.floor((items.length - 1) / 2)], items[items.length - 1]];
}
