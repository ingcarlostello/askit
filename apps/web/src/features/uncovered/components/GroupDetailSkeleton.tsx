import { getTranslations } from "next-intl/server";
import { Card, Skeleton } from "@/components/ui";

// Shaped like a group's detail while it loads (design 2h).
export async function GroupDetailSkeleton() {
  const t = await getTranslations("uncovered.detail");

  return (
    <div role="status" aria-label={t("loading")}>
      <GroupDetailPlaceholder />
    </div>
  );
}

// The detail's shape, also beside the list while the whole section loads.
export function GroupDetailPlaceholder() {
  return (
    <Card className="flex flex-col gap-4">
      <Skeleton className="h-7 w-32" />
      <Skeleton className="h-8 w-4/5" />
      <Skeleton className="h-4 w-3/5" />
      <Skeleton className="h-18 w-full rounded-lg" />
      <Skeleton className="h-18 w-full rounded-lg" />
      <Skeleton className="h-18 w-full rounded-lg" />
    </Card>
  );
}
