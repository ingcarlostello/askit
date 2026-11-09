import { getTranslations } from "next-intl/server";
import { Card, Skeleton } from "@/components/ui";

// Shaped like the detail while a conversation loads (design 2b).
export async function ConversationDetailSkeleton() {
  const t = await getTranslations("conversations.detail");

  return (
    <div role="status" aria-label={t("loading")}>
      <Card className="flex flex-col gap-4">
        <div className="flex items-center gap-3">
          <Skeleton className="size-10 shrink-0" />
          <div className="flex grow flex-col gap-2">
            <Skeleton className="h-4 w-2/5" />
            <Skeleton className="h-3 w-3/5" />
          </div>
        </div>
        <Skeleton className="ml-auto h-11 w-2/5 rounded-lg" />
        <Skeleton className="h-24 w-4/5 rounded-lg" />
        <Skeleton className="ml-auto h-11 w-1/3 rounded-lg" />
        <Skeleton className="h-16 w-3/5 rounded-lg" />
      </Card>
    </div>
  );
}
