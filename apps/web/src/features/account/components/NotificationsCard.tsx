import { getTranslations } from "next-intl/server";
import { Card } from "@/components/ui";

// Notifications (design 2j): a text card, with no switch. Askit writes only at
// 80 % and 100 % of each period's questions, and the 100 % one says the link
// and the widget stopped, so it isn't one to turn off (plan, 8.7).
export async function NotificationsCard() {
  const t = await getTranslations("account.notifications");

  return (
    <Card aria-labelledby="notifications-title" className="flex flex-col gap-3">
      <h2 id="notifications-title" className="text-card-title">
        {t("title")}
      </h2>
      <p className="text-body-sm text-fg-muted">{t("when")}</p>
      <p className="text-body-sm text-fg-muted">{t("why")}</p>
    </Card>
  );
}
