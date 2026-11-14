import { getTranslations } from "next-intl/server";
import { Card, Skeleton } from "@/components/ui";
import { AssistantColumns } from "./AssistantColumns";

// Shaped like the form's cards and, on desktop, the preview beside them while
// the page loads (design 2d).
export async function AssistantSkeleton() {
  const t = await getTranslations("assistant");

  return (
    <div role="status" aria-label={t("loading")}>
      <AssistantColumns
        form={[0, 1, 2].map((card) => (
          <Card key={card} className="flex flex-col gap-4">
            <Skeleton className="h-6 w-40" />
            <Skeleton className="h-3 w-64 max-w-full" />
            <Skeleton className="h-12 w-full" />
          </Card>
        ))}
        preview={
          <Card className="flex flex-col gap-3">
            <Skeleton className="h-6 w-32" />
            <Skeleton className="h-3 w-56 max-w-full" />
            <Skeleton className="mt-1 h-110 w-full rounded-lg" />
          </Card>
        }
      />
    </div>
  );
}
