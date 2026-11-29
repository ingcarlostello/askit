import { useClerk, useReverification } from "@clerk/nextjs";
import { isReverificationCancelledError } from "@clerk/nextjs/errors";
import { useLocale } from "next-intl";
import { useState } from "react";
import { deleteAccountAction } from "../actions/delete-account.action";
import type { DeleteState } from "../account.types";

// Deleting the account (design 2j): the dialog closes before the action runs,
// so Clerk's reverification can open over the page; a cancelled one goes back
// to the start. Once deleted, the browser's session ends and the landing opens.
// A failure keeps a retry, which runs every step again.
export function useDeleteAccount() {
  const deleteAccount = useReverification(deleteAccountAction);
  const { signOut } = useClerk();
  const locale = useLocale();
  const [state, setState] = useState<DeleteState>("idle");

  async function confirm() {
    setState("deleting");
    try {
      const result = await deleteAccount();
      if (!result.ok) {
        setState("failed");
        return;
      }
      setState("deleted");
      await leave(signOut, `/${locale}`);
    } catch (error) {
      setState(isReverificationCancelledError(error) ? "idle" : "failed");
    }
  }

  return {
    state,
    open: () => setState("confirming"),
    cancel: () => setState("idle"),
    confirm,
  };
}

// The Clerk user is gone: signing out only clears this browser's session, and
// if Clerk refuses for that, the landing opens anyway.
async function leave(signOut: ReturnType<typeof useClerk>["signOut"], landing: string) {
  try {
    await signOut({ redirectUrl: landing });
  } catch {
    window.location.assign(landing);
  }
}
