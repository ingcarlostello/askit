import { getTranslations } from "next-intl/server";
import { Card, Skeleton } from "@/components/ui";

// Shaped like the list card while the conversations load (design 2b).
export async function ConversationsSkeleton() {
  const t = await getTranslations("conversations");

  return (
    <div role="status" aria-label={t("loading")}>
      <Card className="flex flex-col gap-4">
        <Skeleton className="h-6 w-48" />
        <Skeleton className="h-3 w-32" />
        <Skeleton className="h-12 w-full" />
        <Skeleton className="h-10 w-3/4 rounded-lg" />
        {[0, 1, 2, 3].map((row) => (
          <Skeleton key={row} className="h-24 w-full rounded-lg" />
        ))}
      </Card>
    </div>
  );
}
