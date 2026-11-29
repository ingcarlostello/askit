import { publicEnv } from "@/lib/public-env";
import type { Result } from "@/lib/result.types";
import { errorFrom, NETWORK_ERROR, type ApiError } from "./errors";

// Room for 10 MB of originals on a slow connection.
const TIMEOUT_MS = 120_000;

export type AccountExport = {
  file: Blob;
  // The API's Content-Disposition, which names the file in the person's language.
  disposition: string | null;
};

type ExportRequest = {
  /** The owner's Clerk session token, which the API verifies. */
  token: string;
  /** The language the ZIP's files and columns are named in. */
  locale: string;
};

// The account's data as one ZIP (plan, 8.7d), straight from the API to the
// browser, like an upload: through the web's server, up to 10 MB would pass
// twice for nothing (rules, 3).
export async function fetchAccountExport({ token, locale }: ExportRequest): Promise<Result<AccountExport, ApiError>> {
  const url = new URL("/account/export", publicEnv.NEXT_PUBLIC_API_URL);
  url.searchParams.set("locale", locale);
  try {
    const response = await fetch(url, {
      headers: { Authorization: `Bearer ${token}` },
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (!response.ok) return { ok: false, error: errorFrom(await response.json().catch(() => null)) };
    const file = await response.blob();
    return { ok: true, value: { file, disposition: response.headers.get("content-disposition") } };
  } catch {
    // Unreachable, or past the wait.
    return { ok: false, error: NETWORK_ERROR };
  }
}
