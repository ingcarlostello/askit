import { getTranslations } from "next-intl/server";
import type { ReactNode } from "react";
import { LocaleSwitchGuard } from "@/components/LocaleSwitchGuard";

// A business's chat page for its visitors (designs 2e and 2f): full screen on
// a phone and in a widget's window, on the canvas from a tablet up. A new
// language clears the chat, so the switcher warns first while it has answers.
export async function VisitorFrame({ children }: { children: ReactNode }) {
  const t = await getTranslations("link");

  return (
    <LocaleSwitchGuard
      warning={{
        title: t("languageWarning.title"),
        description: t("languageWarning.detail"),
        confirmLabel: t("languageWarning.confirm"),
        cancelLabel: t("languageWarning.cancel"),
      }}
    >
      <div className="flex min-h-dvh flex-col bg-card sm:bg-canvas sm:px-6 lg:px-8">
        <div className="mx-auto flex w-full max-w-310 flex-1 flex-col">{children}</div>
      </div>
    </LocaleSwitchGuard>
  );
}
