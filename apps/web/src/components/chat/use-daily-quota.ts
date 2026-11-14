"use client";

import { useFormatter } from "next-intl";
import { useEffect, useState } from "react";
import { quotaAfterReset } from "./chat.helpers";
import type { AskError, ChatQuota } from "./chat.types";

// A chat's questions for today (plan, 10.3): as the page loaded them (null if
// it couldn't), then as each answer brings them. Its own state, so "New chat"
// keeps the day's count.
export function useDailyQuota(loaded: ChatQuota | null, timeZone: string) {
  const format = useFormatter();
  const [quota, setQuota] = useState(loaded);
  const resetsAt = quota?.resets_at;

  // At 00:00 UTC the day's questions come back and the limit's card goes,
  // without a reload. An effect: only the browser knows when that moment comes.
  useEffect(() => {
    if (resetsAt === undefined) return;
    const wait = Math.max(Date.parse(resetsAt) - Date.now(), 0);
    const timer = window.setTimeout(() => setQuota((current) => current && quotaAfterReset(current)), wait);
    return () => window.clearTimeout(timer);
  }, [resetsAt]);

  // What an answer, or a question turned away, says about the day's count.
  function update(result: { ok: true; value: { quota: ChatQuota } } | { ok: false; error: AskError }) {
    if (result.ok) setQuota(result.value.quota);
    else if (result.error === "limitReached") setQuota((current) => current && { ...current, questions_left: 0 });
  }

  return {
    quota,
    update,
    // Until the count is known, questions can be asked: the API still counts them.
    canAsk: quota === null || quota.questions_left > 0,
    // 00:00 UTC, in the person's time.
    resetTime: quota ? format.dateTime(new Date(quota.resets_at), { timeStyle: "short", timeZone }) : "",
  };
}
