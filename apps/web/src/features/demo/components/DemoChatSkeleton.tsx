import { getTranslations } from "next-intl/server";
import { ChatColumns } from "@/components/chat/ChatColumns";
import { Card, Skeleton } from "@/components/ui";

// Shaped like the chat and, on desktop, the sources beside it while the page
// loads (design 2c).
export async function DemoChatSkeleton() {
  const t = await getTranslations("demo");

  return (
    <div role="status" aria-label={t("loading")}>
      <ChatColumns
        chat={
          <Card className="flex flex-col gap-4">
            <Skeleton className="h-6 w-48" />
            <Skeleton className="h-3 w-56 max-w-full" />
            <Skeleton className="h-30 w-4/5 rounded-lg" />
            <Skeleton className="ml-auto h-11 w-2/5 rounded-lg" />
            <Skeleton className="mt-4 h-13 w-full" />
            <Skeleton className="h-4 w-1/2" />
          </Card>
        }
        sources={
          <Card className="flex flex-col gap-4">
            <Skeleton className="h-6 w-24" />
            <Skeleton className="h-3 w-48 max-w-full" />
            {[0, 1, 2, 3].map((row) => (
              <Skeleton key={row} className="h-16 w-full rounded-lg" />
            ))}
          </Card>
        }
      />
    </div>
  );
}
