import { useAuth } from "@clerk/nextjs";
import { useLocale } from "next-intl";
import { useState } from "react";
import { fetchAccountExport } from "@/lib/api/download";
import { FILE_URL_LIFETIME_MS } from "../account.constants";
import { exportFailure, exportFileName } from "../account.helpers";
import type { DataExportState } from "../account.types";

// "Download my data" (design 2j): asks the API for the ZIP with the owner's
// session, in the page's language, and hands it to the browser to save. One at
// a time; the API allows 5 an hour.
export function useDataExport() {
  const { getToken } = useAuth();
  const locale = useLocale();
  const [state, setState] = useState<DataExportState>({ kind: "idle" });

  async function download() {
    if (state.kind === "preparing") return;
    setState({ kind: "preparing" });
    const token = await getToken();
    if (token === null) {
      setState({ kind: "failed" });
      return;
    }
    const result = await fetchAccountExport({ token, locale });
    if (!result.ok) {
      setState(exportFailure(result.error, Date.now()));
      return;
    }
    save(result.value.file, exportFileName(result.value.disposition));
    setState({ kind: "idle" });
  }

  return { state, download };
}

// The browser's own download, from the file in memory. Its address is freed
// once the browser has taken the file: freed at once, Chrome drops the
// download halfway.
function save(file: Blob, name: string) {
  const url = URL.createObjectURL(file);
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), FILE_URL_LIFETIME_MS);
}
