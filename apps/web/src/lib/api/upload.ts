import { publicEnv } from "@/lib/public-env";
import type { Result } from "@/lib/result.types";
import { errorFrom, NETWORK_ERROR, type ApiError } from "./errors";

export const ABORTED: ApiError = { code: "ABORTED" };
// Room for a 10 MB file on a slow connection.
const TIMEOUT_MS = 120_000;

type FileUpload = {
  /** The owner's Clerk session token, which the API verifies. */
  token: string;
  file: File;
  /** The document a new version replaces; none for a new document. */
  replaces: string | null;
  /** Share sent so far, 0–1. */
  onProgress: (sent: number) => void;
};

// Uploads one file straight from the browser to the API, the one call that
// doesn't go through the web's server: it needs upload progress, which fetch
// can't report, and server actions take at most 1 MB (rules, 3).
export function uploadDocumentFile({ token, file, replaces, onProgress }: FileUpload) {
  const request = new XMLHttpRequest();
  const done = new Promise<Result<null, ApiError>>((resolve) => {
    const path = replaces ? `/documents/${encodeURIComponent(replaces)}/file` : "/documents";
    request.open(replaces ? "PUT" : "POST", new URL(path, publicEnv.NEXT_PUBLIC_API_URL));
    request.setRequestHeader("Authorization", `Bearer ${token}`);
    request.responseType = "json";
    request.timeout = TIMEOUT_MS;
    request.upload.onprogress = (event) => {
      if (event.lengthComputable) onProgress(event.loaded / event.total);
    };
    request.onload = () => {
      const isSuccess = request.status >= 200 && request.status < 300;
      resolve(isSuccess ? { ok: true, value: null } : { ok: false, error: errorFrom(request.response) });
    };
    request.onerror = () => resolve({ ok: false, error: NETWORK_ERROR });
    request.ontimeout = () => resolve({ ok: false, error: NETWORK_ERROR });
    request.onabort = () => resolve({ ok: false, error: ABORTED });

    const form = new FormData();
    form.append("file", file);
    request.send(form);
  });

  return { done, abort: () => request.abort() };
}
