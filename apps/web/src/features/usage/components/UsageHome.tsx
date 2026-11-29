import { getTranslations } from "next-intl/server";
import { connection } from "next/server";
import { LoadError } from "@/components/LoadError";
import { getOwnerTimeZone } from "@/features/account/account.service";
import { getUsage } from "../usage.service";
import { NotCounted } from "./NotCounted";
import { QuestionsSoFar } from "./QuestionsSoFar";
import { UsageBreakdowns } from "./UsageBreakdowns";
import { UsageMeters } from "./UsageMeters";
import { UsageNotice } from "./UsageNotice";
import { UsageTitle } from "./UsageTitle";

// Usage (design 2i), read with the owner's session: the notice past 80 %, the
// plan's three limits, the period's questions so far against the limit, what
// doesn't count, and where the customers' questions came from.
export async function UsageHome() {
  const [timeZone, t] = await Promise.all([getOwnerTimeZone(), getTranslations("usage")]);
  const result = await getUsage(timeZone);
  if (!result.ok) {
    return (
      <div className="flex flex-col gap-3 sm:gap-7">
        <UsageTitle />
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      </div>
    );
  }

  // Test my bot's reset reads as today or tomorrow from now, which only the
  // request knows (Cache Components).
  await connection();
  const now = new Date();
  const usage = result.value;

  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <UsageTitle />
      <div className="flex flex-col gap-3 sm:gap-4">
        <UsageNotice questions={usage.questions} timeZone={timeZone} />
        <UsageMeters usage={usage} timeZone={timeZone} now={now} />
        <div className="flex flex-col gap-3 sm:gap-4 lg:grid lg:grid-cols-3">
          <QuestionsSoFar
            days={usage.days}
            today={usage.today}
            limit={usage.questions.limit}
            className="lg:col-span-2"
          />
          <NotCounted notCounted={usage.not_counted} limit={usage.questions.limit} />
          <UsageBreakdowns usage={usage} className="lg:col-span-3" />
        </div>
      </div>
    </div>
  );
}
