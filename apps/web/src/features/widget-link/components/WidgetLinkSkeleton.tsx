import { getTranslations } from "next-intl/server";
import { Card, Skeleton } from "@/components/ui";

// Shaped like the section's cards while it loads (design 2f): the link first
// on a phone and a tablet, beside the widget and its sites on a desktop.
export async function WidgetLinkSkeleton() {
  const t = await getTranslations("widgetLink");

  return (
    <div role="status" aria-label={t("loading")} className="flex flex-col gap-4 sm:gap-6 lg:flex-row-reverse lg:items-start">
      <Card className="flex min-w-0 flex-col gap-3 lg:max-w-115 lg:grow-4 lg:basis-90">
        <Skeleton className="h-6 w-40" />
        <Skeleton className="h-12 rounded-lg" />
        <Skeleton className="size-42 self-center rounded-lg" />
      </Card>
      <div className="flex min-w-0 flex-col gap-4 sm:gap-6 lg:grow-7 lg:basis-130">
        <Card className="flex flex-col gap-3">
          <Skeleton className="h-6 w-50" />
          <Skeleton className="h-3 w-3/4" />
          <Skeleton className="mt-1 h-20 rounded-lg" />
          <Skeleton className="h-11 w-36" />
        </Card>
        <Card className="flex flex-col gap-3">
          <Skeleton className="h-6 w-44" />
          <Skeleton className="h-3 w-2/3" />
          <Skeleton className="mt-1 h-12 rounded-full" />
        </Card>
      </div>
    </div>
  );
}
