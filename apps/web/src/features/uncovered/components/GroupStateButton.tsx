"use client";

import { useTranslations } from "next-intl";
import { appIcons, Button } from "@/components/ui";
import { useGroupActions } from "../hooks/use-group-actions";
import type { UncoveredView } from "../uncovered.types";

type GroupStateButtonProps = {
  groupId: string;
  view: UncoveredView;
  isChosen: boolean;
  /** "Restore" a dismissed group, or "Reopen" a resolved one. */
  action: "restore" | "reopen";
};

// Takes a dismissed or resolved group back to Open (design 2h), at once.
export function GroupStateButton({ groupId, view, isChosen, action }: GroupStateButtonProps) {
  const t = useTranslations("uncovered.detail");
  const { change, changeError, isChanging } = useGroupActions({ groupId, view, isChosen });

  return (
    <div className="flex flex-col gap-2">
      <Button
        variant={action === "restore" ? "primary" : "secondary"}
        on="inset"
        icon={appIcons.replace}
        disabled={isChanging}
        onClick={() => change({ action })}
        className="w-full sm:w-auto"
      >
        {t(action)}
      </Button>
      {changeError && (
        <p role="alert" className="flex items-start gap-2 text-label">
          <span aria-hidden className="mt-1.25 size-2 shrink-0 rounded-full bg-danger" />
          {t(`errors.${changeError}`)}
        </p>
      )}
    </div>
  );
}
