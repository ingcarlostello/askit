"use client";

import { useRouter } from "next/navigation";
import { appIcons, Button } from "@/components/ui";

// Loads the page's data again, as LoadError does elsewhere.
export function ReloadButton({ label }: { label: string }) {
  const router = useRouter();

  return (
    <Button icon={appIcons.replace} onClick={() => router.refresh()} className="mt-2">
      {label}
    </Button>
  );
}
