"use client";

import { useEffect, useRef } from "react";
import type { ChatTurn } from "./chat.types";

// The page scrolls, not the chat, so a new answer would land below the fold
// (plan, 7m). The latest question comes into view when it's asked and again
// when its answer or error arrives. The scroll margins on the log's children
// decide where: the whole question with the box to ask below it when they
// fit, or else the question at the top, so a long answer reads from its start.
// An effect, since only the browser knows where things are on the screen.
export function useFollowLatestTurn(turns: readonly ChatTurn[]) {
  const logRef = useRef<HTMLDivElement>(null);
  const latest = turns.at(-1);
  const step = latest ? `${latest.id}:${latest.status}` : null;

  useEffect(() => {
    if (step === null) return;
    const turn = logRef.current?.lastElementChild;
    if (!(turn instanceof HTMLElement)) return;
    const isMotionReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    turn.scrollIntoView({ block: "nearest", behavior: isMotionReduced ? "auto" : "smooth" });
  }, [step]);

  return logRef;
}
