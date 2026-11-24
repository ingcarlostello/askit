import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Suspense } from "react";
import { PlanGate } from "@/features/billing/components/PlanGate";
import { ConversationsOverview } from "@/features/conversations/components/ConversationsOverview";
import { ConversationsSkeleton } from "@/features/conversations/components/ConversationsSkeleton";
import { ConversationsTitle } from "@/features/conversations/components/ConversationsTitle";

type Props = PageProps<"/[locale]/conversations">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "conversations" });
  return { title: t("metaTitle") };
}

// Design 2b: the list and a conversation's detail, both in the URL.
export default async function ConversationsPage({ params, searchParams }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <Suspense
      fallback={
        <div className="flex flex-col gap-3 sm:gap-7">
          <ConversationsTitle />
          <ConversationsSkeleton />
        </div>
      }
    >
      <PlanGate title={<ConversationsTitle />}>
        <ConversationsOverview searchParams={searchParams} />
      </PlanGate>
    </Suspense>
  );
}
