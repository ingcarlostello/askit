"use client";

import { Upload } from "lucide-react";
import { useState, type DragEvent, type ReactNode } from "react";
import { cx } from "@/lib/cx";

type UploadZoneProps = {
  /** "Drag or choose files" */
  title: string;
  /** Accepted formats, shown under the title. */
  formats: string;
  /** "2.4 MB of 10 MB used" */
  usageLabel: string;
  /** Share of the 10 MB already used, 0–1. */
  usage: number;
  /** <input accept>, e.g. ".pdf,.docx,.txt". */
  accept?: string;
  onFiles?: (files: File[]) => void;
  /** Invalid file: shown inside the zone with a red left border. */
  error?: ReactNode;
  className?: string;
};

export function UploadZone({
  title,
  formats,
  usageLabel,
  usage,
  accept,
  onFiles,
  error,
  className,
}: UploadZoneProps) {
  const [dragging, setDragging] = useState(false);

  function onDrop(e: DragEvent) {
    e.preventDefault();
    setDragging(false);
    onFiles?.([...e.dataTransfer.files]);
  }

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={onDrop}
      className={cx(
        "flex flex-col gap-4 rounded-lg border border-dashed border-dash p-5 transition-colors duration-120 has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-ink",
        dragging ? "bg-lime-pale" : "bg-inset",
        className,
      )}
    >
      <label className="flex cursor-pointer flex-col items-center gap-3 text-center">
        <span className="grid size-11 place-items-center rounded-full bg-raised">
          <Upload size={18} aria-hidden />
        </span>
        <span className="text-body text-fg">{title}</span>
        <span className="text-caption text-fg-muted">{formats}</span>
        <input
          type="file"
          multiple
          accept={accept}
          className="sr-only"
          onChange={(e) => onFiles?.([...(e.target.files ?? [])])}
        />
      </label>

      {error && (
        <div
          role="alert"
          className="rounded-md border-l-3 border-danger bg-raised px-4 py-3 text-body-sm text-fg"
        >
          {error}
        </div>
      )}

      <div className="flex flex-col gap-2">
        <span className="text-caption text-fg-muted">{usageLabel}</span>
        <span aria-hidden className="h-1.5 overflow-hidden rounded-full bg-raised">
          <span
            className="block h-full rounded-full bg-lime"
            style={{ width: `${Math.min(Math.max(usage, 0), 1) * 100}%` }}
          />
        </span>
      </div>
    </div>
  );
}
