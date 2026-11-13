import { describe, expect, it } from "vitest";
import { deepMerge, isPlainObject } from "./deep-merge.utils";

describe("deepMerge", () => {
  it("replaces only the nested values it's given", () => {
    const base = { signIn: { start: { title: "Entrar", actionLink: "Regístrese" } }, locale: "es-ES" };

    expect(deepMerge(base, { signIn: { start: { actionLink: "Regístrate" } } })).toEqual({
      signIn: { start: { title: "Entrar", actionLink: "Regístrate" } },
      locale: "es-ES",
    });
  });

  it("adds what the base doesn't have", () => {
    expect(deepMerge({}, { signIn: { protectCheck: { title: "Verificando" } } })).toEqual({
      signIn: { protectCheck: { title: "Verificando" } },
    });
  });

  it("leaves both objects as they were", () => {
    const base = { a: { b: "1" } };
    const overrides = { a: { b: "2" } };

    deepMerge(base, overrides);

    expect([base, overrides]).toEqual([{ a: { b: "1" } }, { a: { b: "2" } }]);
  });
});

describe("isPlainObject", () => {
  it.each([
    [{}, true],
    [[], false],
    [null, false],
    ["text", false],
  ])("takes %j as a plain object: %s", (value, expected) => {
    expect(isPlainObject(value)).toBe(expected);
  });
});
