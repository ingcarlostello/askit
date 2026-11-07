import { getTranslations } from "next-intl/server";
import { Card, Skeleton } from "@/components/ui";

// Shaped like the chat card while the page loads (design 2b).
export async function TestBotSkeleton() {
  const t = await getTranslations("testBot");

  return (
    <div role="status" aria-label={t("loading")}>
      <Card className="flex flex-col gap-4">
        <Skeleton className="h-6 w-40" />
        <Skeleton className="h-3 w-64 max-w-full" />
        <Skeleton className="ml-auto h-11 w-2/5 rounded-lg" />
        <Skeleton className="h-24 w-4/5 rounded-lg" />
        <Skeleton className="mt-4 h-13 w-full" />
      </Card>
    </div>
  );
}
