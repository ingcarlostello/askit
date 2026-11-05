"use client";

import { createContext, use, useRef, type ReactNode } from "react";
import { ACCEPTED_EXTENSIONS } from "../documents.constants";
import type { DocumentItem } from "../documents.types";
import { useDocumentUploads } from "../hooks/use-document-uploads";

type Workspace = ReturnType<typeof useDocumentUploads> & {
  limitBytes: number;
  isFull: boolean;
  openFilePicker: () => void;
  pickReplacement: (document: DocumentItem) => void;
};

const WorkspaceContext = createContext<Workspace | null>(null);
const ACCEPT = ACCEPTED_EXTENSIONS.join(",");

// What the header, the upload card and the list share: uploads in progress,
// files turned down and the file pickers. A context for this subtree only
// (rules, 11).
export function DocumentsWorkspace({
  usedBytes,
  limitBytes,
  children,
}: {
  usedBytes: number;
  limitBytes: number;
  children: ReactNode;
}) {
  const uploads = useDocumentUploads({ usedBytes, limitBytes });
  const picker = useRef<HTMLInputElement>(null);
  const replacer = useRef<HTMLInputElement>(null);
  const replacing = useRef<DocumentItem | null>(null);

  const workspace: Workspace = {
    ...uploads,
    limitBytes,
    isFull: usedBytes >= limitBytes,
    openFilePicker: () => picker.current?.click(),
    pickReplacement: (document) => {
      replacing.current = document;
      replacer.current?.click();
    },
  };

  return (
    <WorkspaceContext value={workspace}>
      {children}
      {/* Opened by buttons on the page, so they stay out of the tab order. */}
      <input
        ref={picker}
        type="file"
        multiple
        accept={ACCEPT}
        hidden
        onChange={(event) => {
          uploads.addFiles([...(event.target.files ?? [])]);
          event.target.value = "";
        }}
      />
      <input
        ref={replacer}
        type="file"
        accept={ACCEPT}
        hidden
        onChange={(event) => {
          const file = event.target.files?.[0];
          if (file && replacing.current) uploads.replaceFile(replacing.current, file);
          event.target.value = "";
        }}
      />
    </WorkspaceContext>
  );
}

export function useDocumentsWorkspace(): Workspace {
  const workspace = use(WorkspaceContext);
  if (!workspace) throw new Error("useDocumentsWorkspace must be used inside DocumentsWorkspace");
  return workspace;
}
