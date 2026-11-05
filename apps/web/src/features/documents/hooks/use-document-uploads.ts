"use client";

import { useAuth } from "@clerk/nextjs";
import { useRouter } from "next/navigation";
import { useRef, useState, useTransition } from "react";
import { ABORTED, uploadDocumentFile } from "@/lib/api/upload";
import { checkUpload } from "../documents.helpers";
import type { DocumentItem } from "../documents.types";

export type UploadItem = {
  key: string;
  name: string;
  size: number;
  /** Share sent so far, 0–1. */
  sent: number;
  /** The document this file is a new version of. */
  replaces: string | null;
};

// A file turned down, here or by the API: the code says why.
export type Rejection = { key: string; name: string; code: string };

type Storage = { usedBytes: number; limitBytes: number };

// Files on their way to the API and files turned down. Each upload is its own
// request; when one ends, the list is read again and its row takes over.
export function useDocumentUploads({ usedBytes, limitBytes }: Storage) {
  const { getToken } = useAuth();
  const router = useRouter();
  const [, startTransition] = useTransition();
  const [uploads, setUploads] = useState<UploadItem[]>([]);
  const [rejections, setRejections] = useState<Rejection[]>([]);
  const aborts = useRef(new Map<string, () => void>());

  // Files still uploading already take their room.
  const roomBytes = limitBytes - usedBytes - uploads.reduce((sum, u) => sum + u.size, 0);

  function reject(name: string, code: string) {
    setRejections((current) => [...current, { key: crypto.randomUUID(), name, code }]);
  }

  async function send(file: File, replaces: string | null) {
    const key = crypto.randomUUID();
    const remove = () => setUploads((current) => current.filter((u) => u.key !== key));
    const progress = (sent: number) =>
      setUploads((current) => current.map((u) => (u.key === key ? { ...u, sent } : u)));
    setUploads((current) => [{ key, name: file.name, size: file.size, sent: 0, replaces }, ...current]);

    const token = await getToken();
    if (!token) {
      remove();
      reject(file.name, "UNAUTHORIZED");
      return;
    }
    const upload = uploadDocumentFile({ token, file, replaces, onProgress: progress });
    aborts.current.set(key, upload.abort);
    const result = await upload.done;
    aborts.current.delete(key);

    if (result.ok) {
      // In one transition, so the uploading row goes as its document arrives.
      startTransition(() => {
        remove();
        router.refresh();
      });
      return;
    }
    remove();
    if (result.error.code !== ABORTED.code) reject(file.name, result.error.code);
  }

  function addFiles(files: File[]) {
    setRejections([]);
    let room = roomBytes;
    for (const file of files) {
      const problem = checkUpload(file, room);
      if (problem) {
        reject(file.name, problem);
        continue;
      }
      room -= file.size;
      void send(file, null);
    }
  }

  // The new version frees the room of the old one.
  function replaceFile(document: DocumentItem, file: File) {
    setRejections([]);
    const problem = checkUpload(file, roomBytes + document.size_bytes);
    if (problem) reject(file.name, problem);
    else void send(file, document.id);
  }

  function cancel(key: string) {
    aborts.current.get(key)?.();
  }

  return { uploads, rejections, addFiles, replaceFile, cancel };
}
