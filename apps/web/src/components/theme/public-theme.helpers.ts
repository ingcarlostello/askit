import { PUBLIC_THEME_STORAGE_KEY } from "./public-theme.constants";

export type StoredTheme = "light" | "dark";

// Anything else in the storage (or nothing) means "follow the system".
export function parseStoredTheme(value: string | null): StoredTheme | null {
  return value === "light" || value === "dark" ? value : null;
}

// The data-theme value <html> wears: the stored choice, else "system",
// which the CSS turns into the operating system's.
export function dataThemeFor(stored: StoredTheme | null): StoredTheme | "system" {
  return stored ?? "system";
}

// The theme in effect, which the toggle shows.
export function resolveTheme(stored: StoredTheme | null, prefersDark: boolean): StoredTheme {
  return stored ?? (prefersDark ? "dark" : "light");
}

// Runs before the page paints, so a dark choice never shows a light flash.
// It repeats parseStoredTheme and dataThemeFor in plain JS: a storage the
// browser blocks leaves "system".
export function publicThemeScript(): string {
  const key = JSON.stringify(PUBLIC_THEME_STORAGE_KEY);
  return `(function(){var t="system";try{var v=localStorage.getItem(${key});if(v==="light"||v==="dark")t=v}catch(e){}document.documentElement.dataset.theme=t})()`;
}
