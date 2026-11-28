import "server-only";
import { apiGet, apiPostAsOwner, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { answerError, groupActionError } from "./uncovered.helpers";
import type { AnswerInput } from "./uncovered.schemas";
import type {
  AnswerError,
  Group,
  GroupActionError,
  GroupList,
  GroupStatus,
  HourCounts,
  StateChange,
  UncoveredList,
} from "./uncovered.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

type ListQuery = { list: UncoveredList; status: GroupStatus; since: Date };

// One list's groups in a status, asked since `since`, with the tabs' open
// counts. The session is checked again here, next to the data (ADR 0004).
export async function listGroups({ list, status, since }: ListQuery): Promise<Result<GroupList, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/uncovered-questions", token, { query: { kind: list, status, since: since.toISOString() } });
}

// One list's questions per UTC hour since `since`, in every status.
export async function countQuestionsByHour({
  list,
  since,
}: Omit<ListQuery, "status">): Promise<Result<HourCounts, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/uncovered-questions/hours", token, { query: { kind: list, since: since.toISOString() } });
}

// One group with its latest wordings and its FAQ, whatever the period. The API
// answers UNCOVERED_GROUP_NOT_FOUND for one that isn't the business's, or that
// went with its conversations.
export async function getGroup(id: string): Promise<Result<Group, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/uncovered-questions/{group_id}", token, { params: { group_id: id } });
}

// Saves the answer as an FAQ in the business's documents, which resolves the
// group; the API processes it after answering. Only an open group is answered.
export async function answerGroup(id: string, input: AnswerInput): Promise<Result<void, AnswerError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: { kind: "signedOut" } };
  const result = await apiPostAsOwner("/uncovered-questions/{group_id}/answer", input, token, {
    params: { group_id: id },
  });
  return result.ok ? { ok: true, value: undefined } : { ok: false, error: answerError(result.error) };
}

// Dismisses, restores, marks as covered, reopens or moves the group. One that
// no longer applies to the group as it is now comes back as "changed".
export async function changeGroupState(id: string, change: StateChange): Promise<Result<void, GroupActionError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "signedOut" };
  const result = await apiPostAsOwner("/uncovered-questions/{group_id}/state", change, token, {
    params: { group_id: id },
  });
  return result.ok ? { ok: true, value: undefined } : { ok: false, error: groupActionError(result.error.code) };
}
