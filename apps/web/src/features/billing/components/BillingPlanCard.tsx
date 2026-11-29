import { getFormatter, getTranslations } from "next-intl/server";
import { buttonStyles, type Status, StatusBadge } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { PRO_PLAN } from "@/lib/plan.constants";
import { getOwnerTimeZone } from "@/features/account/account.service";
import { PRO_PATH } from "../billing.constants";
import type { BillingPlan } from "../billing.types";
import { PortalButtons } from "./PortalButtons";

// Billing's cards (design 2g): the plan, and beside it a narrower one.
export const BILLING_CARD = "flex flex-col rounded-xl bg-card p-5 shadow-card sm:p-6";
export const PLAN_CARD = "min-w-0 grow-7 basis-130 gap-5";

type Row = { label: string; value: string };

type PlanView = {
  status: string;
  dot?: Status;
  message?: string;
  rows: Row[];
  // The buttons to Polar's portal; the first one leads.
  portal: string[];
};

// The plan, its state and its dates (design 2g), with the buttons to Polar's
// portal, or "Reactivate" to /pro once it ended.
export async function BillingPlanCard({ plan }: { plan: BillingPlan }) {
  const [t, format, timeZone] = await Promise.all([getTranslations("billing"), getFormatter(), getOwnerTimeZone()]);
  const date = (iso: string) => format.dateTime(new Date(iso), { dateStyle: "long", timeZone });
  const dated = (label: string, iso: string | null): Row[] => (iso === null ? [] : [{ label, value: date(iso) }]);
  const questions = (renewal: "questionsPaid" | "questionsComp"): Row => ({
    label: t("rows.questions"),
    value: t(`rows.${renewal}`, { count: format.number(PRO_PLAN.monthlyQuestions, { useGrouping: "always" }) }),
  });
  const price = format.number(PRO_PLAN.priceMinor / 100, {
    style: "currency",
    currency: PRO_PLAN.currency,
    currencyDisplay: "code",
  });

  function pastDueMessage({ answersUntil, isStopped }: Extract<BillingPlan, { kind: "pastDue" }>) {
    if (isStopped) return answersUntil === null ? t("message.stoppedUndated") : t("message.stopped", { date: date(answersUntil) });
    return answersUntil === null ? undefined : t("message.pastDue", { date: date(answersUntil) });
  }

  function planView(): PlanView {
    switch (plan.kind) {
      case "active":
        return {
          status: t("status.active"),
          rows: [...dated(t("rows.nextCharge"), plan.nextChargeAt), questions("questionsPaid")],
          portal: [t("actions.manage")],
        };
      case "ending":
        return {
          status: t("status.ending", {
            date: format.dateTime(new Date(plan.worksUntil), { day: "numeric", month: "short", timeZone }),
          }),
          dot: "warning",
          message: t("message.ending", { date: date(plan.worksUntil) }),
          rows: [...dated(t("rows.worksUntil"), plan.worksUntil), ...dated(t("rows.dataKeptUntil"), plan.dataKeptUntil)],
          portal: [t("actions.keep"), t("actions.manage")],
        };
      case "pastDue":
        return {
          status: t("status.pastDue"),
          dot: "error",
          message: pastDueMessage(plan),
          rows: [
            ...dated(t("rows.failedCharge"), plan.failedAt),
            ...dated(t(plan.isStopped ? "rows.answeredUntil" : "rows.answersUntil"), plan.answersUntil),
          ],
          portal: [t("actions.update")],
        };
      case "ended":
        return {
          status: t("status.ended"),
          message: t("message.ended", { date: date(plan.dataKeptUntil) }),
          rows: [...dated(t("rows.endedOn"), plan.endedAt), ...dated(t("rows.dataKeptUntil"), plan.dataKeptUntil)],
          portal: [],
        };
      case "comp":
        return { status: t("status.comp"), message: t("message.comp"), rows: [questions("questionsComp")], portal: [] };
    }
  }

  const view = planView();

  return (
    <section aria-labelledby="billing-plan" className={cx(BILLING_CARD, PLAN_CARD)}>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-col gap-0.5">
          <p className="text-caption font-medium text-fg-muted">{t("yourPlan")}</p>
          <h2 id="billing-plan" className="text-title">
            Pro
          </h2>
        </div>
        <StatusBadge status={view.dot}>{view.status}</StatusBadge>
      </div>
      <p className="text-body">{plan.kind === "comp" ? t("priceComp") : t("price", { price })}</p>
      {view.message && <p className="text-body-sm text-fg-muted">{view.message}</p>}
      <dl className="grid gap-3 sm:grid-cols-2">
        {view.rows.map(({ label, value }) => (
          <div key={label} className="flex flex-col gap-1 rounded-lg bg-control px-4 py-3.5">
            <dt className="text-caption text-fg-muted">{label}</dt>
            <dd className="text-body">{value}</dd>
          </div>
        ))}
      </dl>
      {view.portal.length > 0 && (
        <div className="flex flex-col gap-3">
          <PortalButtons
            buttons={view.portal.map((label, index) => ({ label, isPrimary: index === 0 }))}
            openingLabel={t("actions.opening")}
            failedMessage={t("portalFailed")}
          />
          <p className="text-label text-fg-muted">{t("portalCaption")}</p>
        </div>
      )}
      {plan.kind === "ended" && (
        <Link href={PRO_PATH} className={cx(buttonStyles(), "w-full sm:w-auto sm:self-start")}>
          {t("actions.reactivate")}
        </Link>
      )}
    </section>
  );
}
