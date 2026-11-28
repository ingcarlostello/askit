"use client";

import { useActionState, useState, useTransition } from "react";
import { requestDetailFocus } from "@/components/detail-focus.store";
import { useRouter } from "@/i18n/navigation";
import { answerGroupAction } from "../actions/answer-group.action";
import { changeGroupStateAction } from "../actions/change-group-state.action";
import { viewHref } from "../uncovered.helpers";
import type { AnswerState, GroupActionError, StateChange, UncoveredView } from "../uncovered.types";

type GroupActionsOptions = {
  groupId: string;
  /** The view the section shows, which stays after an action. */
  view: UncoveredView;
  /** The URL names the group; else it shows as the list's most asked. */
  isChosen: boolean;
};

const IDLE: AnswerState = { status: "idle" };

// The owner's actions on one group (design 2h): "Answer it" and the state
// changes, each through its server action. After one, the view stays and the
// detail shows the group as it is now, its title taking the focus: the page is
// read again or, for a group shown only as the list's most asked, the URL
// names it, since it may leave the list. An action that no longer applied, or
// a group that's gone, also shows the group as it is.
export function useGroupActions({ groupId, view, isChosen }: GroupActionsOptions) {
  const router = useRouter();
  const [isChanging, startChange] = useTransition();
  const [changeError, setChangeError] = useState<GroupActionError | null>(null);

  function showGroup(error: GroupActionError | null) {
    if (error === null) {
      requestDetailFocus();
      if (isChosen) router.refresh();
      else router.replace(viewHref(view, groupId), { scroll: false });
      return;
    }
    if (error === "changed" || error === "gone") router.refresh();
  }

  const [answerState, answer, isAnswering] = useActionState(async (previous: AnswerState, formData: FormData) => {
    const next = await answerGroupAction(groupId, previous, formData);
    if (next.status === "saved") showGroup(null);
    if (next.status === "error" && next.formError && next.formError.kind !== "noRoom") {
      showGroup(next.formError.kind);
    }
    return next;
  }, IDLE);

  function change(stateChange: StateChange) {
    startChange(async () => {
      const result = await changeGroupStateAction(groupId, stateChange);
      setChangeError(result.ok ? null : result.error);
      showGroup(result.ok ? null : result.error);
    });
  }

  return { answerState, answer, isAnswering, change, changeError, isChanging };
}
