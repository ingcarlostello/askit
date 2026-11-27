import "server-only";
import { apiGet, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import type { GroupList, GroupStatus, HourCounts, UncoveredList } from "./uncovered.types";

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
