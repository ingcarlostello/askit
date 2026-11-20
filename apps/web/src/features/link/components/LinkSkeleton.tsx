import { getTranslations } from "next-intl/server";
import { ChatColumns } from "@/components/chat/ChatColumns";
import { Card, Skeleton } from "@/components/ui";
import { PoweredBy } from "@/components/visitor/PoweredBy";

// Shaped like the header and the chat, with the sources beside it on desktop,
// while the link's page loads (design 2e).
export async function LinkSkeleton() {
  const t = await getTranslations("link");

  return (
    <>
      <div role="status" aria-label={t("loading")} className="flex flex-col gap-4 px-4 py-3 sm:px-0">
        <div className="flex items-center gap-2.5">
          <Skeleton className="size-11 rounded-full" />
          <Skeleton className="h-5 w-40" />
        </div>
        <ChatColumns
          chat={
            <Card className="flex flex-col gap-4">
              <Skeleton className="h-16 w-4/5 rounded-lg" />
              <Skeleton className="h-10 w-3/5" />
              <Skeleton className="mt-4 h-13 w-full" />
              <Skeleton className="h-4 w-2/3" />
            </Card>
          }
          sources={
            <Card className="flex flex-col gap-4">
              <Skeleton className="h-6 w-24" />
              {[0, 1, 2].map((row) => (
                <Skeleton key={row} className="h-16 w-full rounded-lg" />
              ))}
            </Card>
          }
        />
      </div>
      <PoweredBy className="mt-auto py-3" />
    </>
  );
}
