"use client";

import { useRef, useState, type RefObject } from "react";
import { flushSync } from "react-dom";
import { DESKTOP_MEDIA_QUERY } from "./chat.constants";

type Sources = {
  showSources: (turnId: string, open: number | null) => void;
  closeSources: () => void;
};

// Where a chat opens its sources and where the focus goes: beside the chat on
// desktop and in a sheet below it, with the focus on what just opened; back to
// the question box after a button that sends, retries or starts over. A
// widget's window shares its question box's ref, to focus it when it opens.
export function useChatFocus(
  { showSources, closeSources }: Sources,
  sharedComposerRef?: RefObject<HTMLInputElement | null>,
) {
  const ownComposerRef = useRef<HTMLInputElement>(null);
  const composerRef = sharedComposerRef ?? ownComposerRef;
  const panelRef = useRef<HTMLElement>(null);
  const [isSheetOpen, setSheetOpen] = useState(false);

  // Sending, trying again and starting over each disable or remove the button
  // that had the focus, so it goes back to the question box instead of the page.
  function thenFocusComposer<Args extends unknown[]>(action: (...args: Args) => void) {
    return (...args: Args) => {
      action(...args);
      composerRef.current?.focus();
    };
  }

  function openSources(turnId: string, open: number | null) {
    if (!window.matchMedia(DESKTOP_MEDIA_QUERY).matches) {
      showSources(turnId, open);
      setSheetOpen(true);
      return;
    }
    // Rendered at once, so the focus can move to what just opened beside the chat.
    flushSync(() => showSources(turnId, open));
    const opened = panelRef.current?.querySelector<HTMLElement>('[aria-expanded="true"]');
    (opened ?? panelRef.current)?.focus();
  }

  function closeSheet() {
    setSheetOpen(false);
    closeSources();
  }

  return { composerRef, panelRef, isSheetOpen, thenFocusComposer, openSources, closeSheet };
}
