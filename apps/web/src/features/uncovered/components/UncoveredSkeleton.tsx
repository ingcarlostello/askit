import { getTranslations } from "next-intl/server";
import { Card, Skeleton } from "@/components/ui";

// Shaped like the lists' and the map's card, and the list, while they load
// (design 2h).
export async function UncoveredSkeleton() {
  const t = await getTranslations("uncovered");

  return (
    <div role="status" aria-label={t("loading")} className="flex flex-col gap-3 sm:gap-7">
      <Card className="flex flex-col gap-5">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <Skeleton className="h-13 w-full rounded-lg sm:max-w-120" />
          <Skeleton className="h-12 w-full sm:w-60" />
        </div>
        <Skeleton className="h-24 w-full rounded-lg sm:h-30" />
      </Card>
      <Card className="flex flex-col gap-4">
        <Skeleton className="h-6 w-48" />
        <Skeleton className="h-3 w-72 max-w-full" />
        <Skeleton className="h-13 w-full rounded-lg" />
        {[0, 1, 2].map((row) => (
          <Skeleton key={row} className="h-22 w-full rounded-lg" />
        ))}
      </Card>
    </div>
  );
}
