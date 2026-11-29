import { getTranslations } from "next-intl/server";
import { Card, KpiCard, KpiRow, Skeleton } from "@/components/ui";
import { cx } from "@/lib/cx";

// On the dark card the blocks are a light tint of its text color.
const ON_DARK = "block rounded-full bg-on-inverse/12 motion-safe:animate-pulse";

// Shaped like the meters, the chart and the breakdowns while they load.
export async function UsageSkeleton() {
  const t = await getTranslations("usage");

  return (
    <div role="status" aria-label={t("loading")} className="flex flex-col gap-3 sm:gap-4">
      <KpiRow>
        <KpiCard tone="dark">
          <span aria-hidden className={cx(ON_DARK, "h-4 w-1/3")} />
          <span aria-hidden className={cx(ON_DARK, "mt-auto h-10 w-1/2")} />
          <span aria-hidden className={cx(ON_DARK, "h-1.5 w-full")} />
        </KpiCard>
        {[0, 1].map((card) => (
          <KpiCard key={card}>
            <Skeleton className="h-4 w-1/2" />
            <Skeleton className="mt-auto h-10 w-1/3" />
            <Skeleton className="h-1.5 w-full" />
          </KpiCard>
        ))}
      </KpiRow>
      <Card className="flex flex-col gap-4">
        <Skeleton className="h-6 w-48" />
        <Skeleton className="h-40 w-full" />
      </Card>
    </div>
  );
}
