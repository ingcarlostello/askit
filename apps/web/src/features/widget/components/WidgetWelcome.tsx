import { getTranslations } from "next-intl/server";
import { BotBubble, SuggestedQuestions } from "@/components/ui";
import { PoweredBy } from "@/components/visitor/PoweredBy";
import { VisitorHeader } from "@/components/visitor/VisitorHeader";
import { Link } from "@/i18n/navigation";
import { LEGAL_PATHS } from "@/lib/site.constants";
import type { WidgetPage } from "../widget.types";

// A widget's window as it opens (design 2f), with the link's texts: the
// business's name, its greeting and suggested questions, the visitor notice
// and "Powered by askit". Asking comes with 8.3f2.
export async function WidgetWelcome({ page }: { page: WidgetPage }) {
  const t = await getTranslations("link");
  const values = { business: page.name };

  return (
    <>
      <VisitorHeader business={page.name} logo={page.logo} />
      <main className="flex min-h-0 flex-1 flex-col overflow-y-auto p-4">
        <h1 className="sr-only">{t("chat.title", values)}</h1>
        <div role="log" aria-label={t("chat.log", values)} className="flex flex-col gap-3">
          <BotBubble>{page.greeting ?? t("greeting", values)}</BotBubble>
          {page.suggested_questions.length > 0 && (
            <SuggestedQuestions
              label={t("suggestions.label")}
              questions={page.suggested_questions}
              layout="wrap"
              align="start"
              onCard
            />
          )}
        </div>
      </main>
      <footer className="flex flex-col gap-2.5 border-t border-separator px-4 pt-3">
        <p className="px-1 text-caption text-fg-muted">
          {t.rich("notice", {
            ...values,
            more: (chunks) => (
              <Link
                href={{ pathname: LEGAL_PATHS.privacy, hash: "chats" }}
                target="_blank"
                className="text-fg underline underline-offset-2"
              >
                {chunks}
              </Link>
            ),
          })}
        </p>
        <PoweredBy />
      </footer>
    </>
  );
}
