import { getTranslations } from "next-intl/server";
import { Skeleton } from "@/components/ui";

// Shaped like the window's header, greeting, suggestions and notice while it
// loads (design 2f).
export async function WidgetSkeleton() {
  const t = await getTranslations("link");

  return (
    <div role="status" aria-label={t("loading")} className="flex flex-1 flex-col">
      <div className="flex items-center gap-2.5 border-b border-separator px-4 py-2.5">
        <Skeleton className="size-9" />
        <Skeleton className="h-3.5 w-28" />
        <Skeleton className="ml-auto h-12 w-27" />
      </div>
      <div className="flex flex-1 flex-col gap-3.5 p-4">
        <Skeleton className="h-16 w-4/5 rounded-2xl" />
        <div className="flex gap-2">
          <Skeleton className="h-11 w-35" />
          <Skeleton className="h-11 w-28" />
        </div>
        <Skeleton className="h-11 w-40" />
      </div>
      <div className="flex flex-col gap-2.5 border-t border-separator px-5 py-3">
        <Skeleton className="h-3.5 w-full" />
        <Skeleton className="h-3.5 w-2/3" />
        <Skeleton className="mx-auto mt-1 h-4 w-28" />
      </div>
    </div>
  );
}
