import { getLocale, getTranslations } from "next-intl/server";
import { ChatColumns } from "@/components/chat/ChatColumns";
import { SourcesAside } from "@/components/chat/SourcesAside";
import { LoadError } from "@/components/LoadError";
import { appIcons, buttonStyles, Card, EmptyState } from "@/components/ui";
import { getMyBusiness } from "@/features/dashboard/dashboard.service";
import { Link } from "@/i18n/navigation";
import { getOwnerTimeZone } from "@/features/account/account.service";
import { countReadyDocuments, getTestQuota, listSuggestedQuestions } from "../test-bot.service";
import { TestBotTitle } from "./TestBotTitle";
import { TestChat } from "./TestChat";

// The page, read with the owner's session (design 2b): the test chat, or why
// it can't be used yet. Without a ready document every question would be
// refused, so the page sends the owner to Documents instead. The day's
// questions and the business's name are read alongside, for the chat.
export async function TestBotOverview() {
  const [result, quota, business, timeZone, t] = await Promise.all([
    countReadyDocuments(),
    getTestQuota(),
    getMyBusiness(),
    getOwnerTimeZone(),
    getTranslations("testBot"),
  ]);

  let content;
  if (!result.ok) {
    content = <LoadError message={t("loadError")} retryLabel={t("retry")} />;
  } else if (result.value === 0) {
    content = (
      <ChatColumns
        chat={
          <Card aria-labelledby="test-chat-title" className="flex flex-col gap-5">
            <div className="flex flex-col gap-1">
              <h2 id="test-chat-title" className="text-card-title">
                {t("chat.title")}
              </h2>
              <p className="text-caption text-fg-muted">{t("chat.subtitle")}</p>
            </div>
            <EmptyState
              message={t("noDocuments.title")}
              detail={t("noDocuments.detail")}
              action={
                <Link href="/documents" className={buttonStyles()}>
                  <appIcons.documents size={16} aria-hidden />
                  {t("noDocuments.action")}
                </Link>
              }
            />
          </Card>
        }
        sources={<SourcesAside namespace="testBot" view={null} />}
      />
    );
  } else {
    // Not awaited: the chat shows at once, and the suggestions follow it. They
    // are an extra, so an error just leaves them out.
    const suggestions = listSuggestedQuestions(await getLocale()).then((found) =>
      found.ok ? found.value : [],
    );
    content = (
      <TestChat
        readyDocuments={result.value}
        suggestions={suggestions}
        quota={quota}
        timeZone={timeZone}
        // Without a name, the off-topic hint says "your business" (design 2d).
        business={(business.ok && business.value.name) || t("chat.yourBusiness")}
      />
    );
  }

  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <TestBotTitle />
      {content}
    </div>
  );
}
