"use client";

import { useFormatter } from "next-intl";
import { useEffect, useState } from "react";
import type { Result } from "@/lib/result.types";
import type { AskError, SpamBlocked } from "./chat.types";

// The spam guard's pause of a visitor's chat (plan, 10.3): from the question
// it turned away until the time the API gave. A reload forgets it; the next
// question then gets the same time from the API. Without `timeZone`, the
// browser's: the card only shows after a question, in the browser.
export function useChatPause(timeZone?: string) {
  const format = useFormatter();
  const [pausedUntil, setPausedUntil] = useState<string | null>(null);

  // The pause ends on its own, without a reload. An effect: only the browser
  // knows when that moment comes.
  useEffect(() => {
    if (pausedUntil === null) return;
    const wait = Math.max(Date.parse(pausedUntil) - Date.now(), 0);
    const timer = window.setTimeout(() => setPausedUntil(null), wait);
    return () => window.clearTimeout(timer);
  }, [pausedUntil]);

  // What an answer, or a question turned away, says about the pause.
  function update(result: Result<unknown, AskError> | SpamBlocked) {
    if (!result.ok && "pausedUntil" in result) setPausedUntil(result.pausedUntil);
  }

  return {
    isPaused: pausedUntil !== null,
    // When questions can be sent again, in the person's time.
    resumeTime: pausedUntil
      ? format.dateTime(new Date(pausedUntil), {
          timeStyle: "short",
          timeZone: timeZone ?? Intl.DateTimeFormat().resolvedOptions().timeZone,
        })
      : "",
    update,
  };
}
