import { getTranslations } from "next-intl/server";
import { connection } from "next/server";
import { LoadError } from "@/components/LoadError";
import { UsageNotice } from "@/features/usage/components/UsageNotice";
import { getOwnerTimeZone } from "@/features/account/account.service";
import { checklistProgress } from "../overview.helpers";
import { getOverview } from "../overview.service";
import { LatestQuestions } from "./LatestQuestions";
import { NotCoveredYet } from "./NotCoveredYet";
import { OverviewKpis } from "./OverviewKpis";
import { OverviewTitle } from "./OverviewTitle";
import { QuestionsPerDay } from "./QuestionsPerDay";
import { SetupChecklist } from "./SetupChecklist";

// The dashboard's home (design 2i), read with the owner's session, for the
// customers only: Usage's notice past 80 %, the period's figures, its
// questions per day, the setup
// checklist until it's done, the latest questions and what the documents
// don't cover yet. On desktop the rows reuse the figures' three columns.
export async function OverviewHome() {
  const [timeZone, t] = await Promise.all([getOwnerTimeZone(), getTranslations("overview")]);
  const result = await getOverview(timeZone);
  if (!result.ok) {
    return (
      <div className="flex flex-col gap-3 sm:gap-7">
        <OverviewTitle />
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      </div>
    );
  }

  // The latest questions' days count from now, which only the request knows:
  // a prefetch that already has the cookies stops here (Cache Components).
  await connection();
  const now = new Date();
  const overview = result.value;
  const { done, total } = checklistProgress(overview.checklist);
  const showsChecklist = done < total;

  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <OverviewTitle />
      <div className="flex flex-col gap-3 sm:gap-4">
        <UsageNotice questions={overview.questions} timeZone={timeZone} withLink />
        <OverviewKpis questions={overview.questions} results={overview.results} timeZone={timeZone} />
        <div className="flex flex-col gap-3 sm:gap-4 lg:grid lg:grid-cols-3">
          <QuestionsPerDay
            days={overview.days}
            today={overview.today}
            className={showsChecklist ? "lg:col-span-2" : "lg:col-span-3"}
          />
          {showsChecklist && <SetupChecklist checklist={overview.checklist} />}
          <LatestQuestions questions={overview.latest} timeZone={timeZone} now={now} className="lg:col-span-2" />
          <NotCoveredYet groups={overview.uncovered} />
        </div>
      </div>
    </div>
  );
}
