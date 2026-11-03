// Expected errors travel as values, not exceptions (rules, section 15).
export type Result<T, E> = { ok: true; value: T } | { ok: false; error: E };
