"use client";

import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { Button, Card } from "@/components/ui";

// The API couldn't be reached or failed: say so plainly and offer a retry.
export function DocumentsLoadError() {
  const t = useTranslations("documents.list");
  const router = useRouter();

  return (
    <Card>
      <div
        role="alert"
        className="flex flex-col items-start gap-3 rounded-md border-l-3 border-danger bg-control px-4 py-3"
      >
        <p className="text-body-sm">{t("loadError")}</p>
        <Button variant="secondary" on="inset" onClick={() => router.refresh()}>
          {t("retry")}
        </Button>
      </div>
    </Card>
  );
}
