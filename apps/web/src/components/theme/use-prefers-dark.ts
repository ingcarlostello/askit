import { useSyncExternalStore } from "react";
import { DARK_SCHEME_QUERY } from "./public-theme.constants";

function subscribe(onChange: () => void): () => void {
  const media = window.matchMedia(DARK_SCHEME_QUERY);
  media.addEventListener("change", onChange);
  return () => media.removeEventListener("change", onChange);
}

function snapshot(): boolean {
  return window.matchMedia(DARK_SCHEME_QUERY).matches;
}

// The server can't know it: null until the page hydrates.
function serverSnapshot(): null {
  return null;
}

// Whether the operating system is in dark mode, kept current while it changes.
export function usePrefersDark(): boolean | null {
  return useSyncExternalStore(subscribe, snapshot, serverSnapshot);
}
