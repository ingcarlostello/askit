import { getTranslations } from "next-intl/server";
import { Card, Skeleton } from "@/components/ui";
import { cx } from "@/lib/cx";
import { SUMMARY_CARD, SUMMARY_ROW } from "./DocumentsSummary";

const ROWS = [0, 1, 2, 3, 4];
// On the dark card the blocks are a light tint of its text color.
const ON_DARK = "block rounded-full bg-on-inverse/12 motion-safe:animate-pulse";

// Shaped like the summary cards and the list while they load (design 2a).
export async function DocumentsSkeleton() {
  const t = await getTranslations("documents.list");

  return (
    <div role="status" aria-label={t("loading")} className="flex flex-col gap-3 sm:gap-4">
      <div className={SUMMARY_ROW}>
        <Card tone="dark" className={SUMMARY_CARD}>
          <span aria-hidden className={cx(ON_DARK, "h-4 w-1/3")} />
          <span aria-hidden className={cx(ON_DARK, "mt-auto h-10 w-1/2")} />
          <span aria-hidden className={cx(ON_DARK, "h-1.5 w-full")} />
        </Card>
        {[0, 1].map((card) => (
          <Card key={card} className={SUMMARY_CARD}>
            <Skeleton className="h-4 w-1/2" />
            <Skeleton className="mt-auto h-10 w-1/3" />
            <Skeleton className="h-3 w-2/3" />
          </Card>
        ))}
      </div>
      <Card className="flex flex-col gap-4">
        <Skeleton className="h-6 w-48" />
        <Skeleton className="h-12 w-full" />
        {ROWS.map((row) => (
          <div key={row} className="flex items-center gap-3">
            <Skeleton className="size-10 shrink-0" />
            <div className="flex flex-1 flex-col gap-2">
              <Skeleton className="h-3.5 w-3/5" />
              <Skeleton className="h-3 w-2/5" />
            </div>
            <Skeleton className="hidden h-7 w-20 shrink-0 sm:block" />
          </div>
        ))}
      </Card>
    </div>
  );
}
