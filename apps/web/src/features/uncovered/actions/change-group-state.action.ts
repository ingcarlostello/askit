"use server";

import type { Result } from "@/lib/result.types";
import { groupIdSchema, stateChangeSchema } from "../uncovered.schemas";
import { changeGroupState } from "../uncovered.service";
import type { GroupActionError } from "../uncovered.types";

// Dismiss, restore, mark as covered, reopen or move (design 2h), which apply
// at once. The id and the change come from the browser, so they're checked
// here; the API only changes a group of the owner's business. The browser
// then shows the group as it is now (use-group-actions).
export async function changeGroupStateAction(
  groupId: unknown,
  change: unknown,
): Promise<Result<void, GroupActionError>> {
  const id = groupIdSchema.safeParse(groupId);
  const parsed = stateChangeSchema.safeParse(change);
  if (!id.success || !parsed.success) return { ok: false, error: "failed" };
  return changeGroupState(id.data, parsed.data);
}
