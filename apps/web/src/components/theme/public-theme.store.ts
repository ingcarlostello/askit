import { DARK_SCHEME_QUERY, PUBLIC_THEME_CHANGE_EVENT, PUBLIC_THEME_STORAGE_KEY } from "./public-theme.constants";
import { parseStoredTheme, resolveTheme, type StoredTheme } from "./public-theme.helpers";

// The visitor's theme choice for the public pages, in this browser's storage:
// a display preference, never content (rules 11). A browser that blocks the
// storage keeps the choice in memory until the page reloads.
let choiceInMemory: StoredTheme | null = null;

export function readThemeChoice(): StoredTheme | null {
  try {
    return parseStoredTheme(localStorage.getItem(PUBLIC_THEME_STORAGE_KEY));
  } catch {
    return choiceInMemory;
  }
}

export function saveThemeChoice(choice: StoredTheme): void {
  try {
    localStorage.setItem(PUBLIC_THEME_STORAGE_KEY, choice);
  } catch {
    // Blocked storage: readThemeChoice falls back to this copy.
    choiceInMemory = choice;
  }
  window.dispatchEvent(new Event(PUBLIC_THEME_CHANGE_EVENT));
}

// The theme in effect, for the toggle: the choice, else the system's.
export function readThemeInEffect(): StoredTheme {
  return resolveTheme(readThemeChoice(), window.matchMedia(DARK_SCHEME_QUERY).matches);
}

// Calls back when the choice changes here or in another tab, or the system's
// theme changes.
export function subscribeToTheme(onChange: () => void): () => void {
  const media = window.matchMedia(DARK_SCHEME_QUERY);
  media.addEventListener("change", onChange);
  window.addEventListener("storage", onChange);
  window.addEventListener(PUBLIC_THEME_CHANGE_EVENT, onChange);
  return () => {
    media.removeEventListener("change", onChange);
    window.removeEventListener("storage", onChange);
    window.removeEventListener(PUBLIC_THEME_CHANGE_EVENT, onChange);
  };
}
