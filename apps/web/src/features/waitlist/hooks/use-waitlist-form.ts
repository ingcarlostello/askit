"use client";

import { useActionState, useEffect, useRef } from "react";
import { joinWaitlist } from "../actions/join-waitlist.action";
import type { WaitlistFormState } from "../waitlist.types";

const INITIAL_STATE: WaitlistFormState = { status: "idle" };

// The form's state is the server action's last result. To start over,
// remount the component that calls this hook (give it a new key).
export function useWaitlistForm() {
  const [state, formAction, isPending] = useActionState(joinWaitlist, INITIAL_STATE);
  const successHeadingRef = useRef<HTMLHeadingElement>(null);

  // Move focus to the confirmation so screen readers announce it.
  useEffect(() => {
    if (state.status === "success") successHeadingRef.current?.focus();
  }, [state.status]);

  return { state, formAction, isPending, successHeadingRef };
}
