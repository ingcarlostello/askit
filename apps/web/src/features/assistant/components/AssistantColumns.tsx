import type { ReactNode } from "react";

// The form's cards and, on desktop, the preview beside them, kept in view
// while the form scrolls (design 2d). The preview column never grows past the
// screen, so Save, at its foot, stays in view. Below desktop the preview opens
// in a sheet.
export function AssistantColumns({ form, preview }: { form: ReactNode; preview: ReactNode }) {
  return (
    <div className="flex flex-col gap-3 sm:gap-4 lg:flex-row lg:items-start">
      <div className="flex min-w-0 flex-col gap-3 sm:gap-4 lg:grow-7 lg:basis-130">{form}</div>
      <div className="hidden min-w-0 flex-col gap-4 lg:sticky lg:top-4 lg:flex lg:max-h-[calc(100dvh_-_--spacing(8))] lg:max-w-115 lg:grow-4 lg:basis-90">
        {preview}
      </div>
    </div>
  );
}
