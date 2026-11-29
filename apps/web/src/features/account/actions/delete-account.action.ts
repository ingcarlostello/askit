"use server";

import { auth, clerkClient, reverificationError } from "@clerk/nextjs/server";
import type { Result } from "@/lib/result.types";
import { DELETE_REVERIFICATION } from "../account.constants";
import { deleteAccountData } from "../account.service";

// Deletes the account (plan, 8.7e2; ADR 0011), inside Clerk's reverification:
// without a first factor from the last 10 minutes it answers Clerk's hint, and
// useReverification asks the person to verify and calls it again. The API
// deletes Polar's customer and Askit's data, then the Clerk user goes last.
// If that last step fails, calling it again repeats both: the API's tombstone
// keeps the account empty meanwhile.
export async function deleteAccountAction() {
  const { userId, has } = await auth();
  if (!userId) return failed();
  if (!has({ reverification: DELETE_REVERIFICATION })) return reverificationError(DELETE_REVERIFICATION);
  const deleted = await deleteAccountData();
  if (!deleted.ok) {
    return deleted.error === "reverify" ? reverificationError(DELETE_REVERIFICATION) : failed();
  }
  try {
    await (await clerkClient()).users.deleteUser(userId);
  } catch {
    // Clerk unreachable: the person retries, and both steps run again.
    return failed();
  }
  return { ok: true, value: null } satisfies Result<null, "failed">;
}

function failed() {
  return { ok: false, error: "failed" } satisfies Result<null, "failed">;
}
