import { getTranslations } from "next-intl/server";
import { appIcons, type AppIconName } from "@/components/ui";
import { PoweredBy } from "./PoweredBy";
import { ReloadButton } from "./ReloadButton";
import type { VisitorPageState } from "./visitor.types";
import { VisitorHeader } from "./VisitorHeader";

const ICONS = {
  notFound: "search",
  unavailable: "chatOff",
  loadError: "replace",
} as const satisfies Record<VisitorPageState, AppIconName>;

// What a business's chat page shows its visitors instead of the chat (design
// 2e), with the link's texts: an address no business has, a chat that isn't
// available, or a page that couldn't load. Never the business's name or channel.
export async function VisitorState({ state }: { state: VisitorPageState }) {
  const t = await getTranslations(`link.${state}`);
  const Icon = appIcons[ICONS[state]];

  return (
    <>
      <VisitorHeader />
      <main className="flex flex-1 flex-col items-center justify-center px-6 py-6 sm:px-0">
        <div
          role={state === "loadError" ? "alert" : "status"}
          className="flex w-full max-w-115 flex-col items-center gap-3 text-center sm:rounded-2xl sm:bg-card sm:px-8 sm:py-10"
        >
          <span className="grid size-14 place-items-center rounded-full bg-control">
            <Icon size={24} aria-hidden />
          </span>
          <h1 className="text-title text-balance">{t("title")}</h1>
          <p className="max-w-85 text-body-sm text-fg-muted">{t("detail")}</p>
          {state === "loadError" && <ReloadButton label={t("retry")} />}
        </div>
      </main>
      <PoweredBy className="py-3" />
    </>
  );
}
