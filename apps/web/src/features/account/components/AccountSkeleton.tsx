import { getTranslations } from "next-intl/server";
import { Card, Skeleton } from "@/components/ui";
import { ACCOUNT_CARDS } from "./AccountHome";

// Shaped like the profile and the language and time zone while they load.
export async function AccountSkeleton() {
  const t = await getTranslations("account");

  return (
    <div role="status" aria-label={t("loading")} className={ACCOUNT_CARDS}>
      <Card className="flex flex-col gap-4">
        <Skeleton className="h-6 w-1/3" />
        <div className="flex items-center gap-3">
          <Skeleton className="size-14 shrink-0" />
          <div className="flex flex-1 flex-col gap-2">
            <Skeleton className="h-4.5 w-1/2" />
            <Skeleton className="h-4 w-2/3" />
          </div>
        </div>
        <Skeleton className="h-11 w-36" />
      </Card>
      <Card className="flex flex-col gap-5">
        <Skeleton className="h-6 w-1/2" />
        <Skeleton className="h-11 w-48 rounded-lg" />
        <Skeleton className="h-12 w-full" />
      </Card>
    </div>
  );
}
