import { z } from "zod";
import {
  ANSWER_MAX_CHARS,
  ANSWER_QUESTION_MAX_CHARS,
  DEFAULT_VIEW,
  GROUP_STATUSES,
  PERIODS,
  UNCOVERED_LISTS,
} from "./uncovered.constants";

// The section's view in the URL (rules, 11), checked at the boundary: a value
// it doesn't know is the default one, as if it weren't there.
export const uncoveredViewSchema = z.object({
  list: z.enum(UNCOVERED_LISTS).catch(DEFAULT_VIEW.list),
  status: z.enum(GROUP_STATUSES).catch(DEFAULT_VIEW.status),
  period: z.enum(PERIODS).catch(DEFAULT_VIEW.period),
});

// The group open in the detail (?group=), apart from the view: changing the
// list, the status or the period closes it. Anything but an id is ignored.
export const chosenGroupSchema = z.uuid().optional().catch(undefined);

// A group's id as an action gets it from the browser.
export const groupIdSchema = z.uuid();

// "Answer it", checked as the API will (apps/api, uncovered/schemas.py). Each
// message is a key under uncovered.detail.answer.errors.
export const answerFormSchema = z.object({
  question: z
    .string()
    .trim()
    .min(1, { error: "questionRequired" })
    .max(ANSWER_QUESTION_MAX_CHARS, { error: "questionTooLong" })
    // One line: no line breaks or other control characters.
    .regex(/^\P{Cc}+$/u, { error: "questionInvalid" }),
  answer: z
    .string()
    .trim()
    .min(1, { error: "answerRequired" })
    .max(ANSWER_MAX_CHARS, { error: "answerTooLong" }),
});

export type AnswerInput = z.infer<typeof answerFormSchema>;

// What else the owner does with a group, as the browser sends it: the list
// goes with "move", and only with it.
export const stateChangeSchema = z.union([
  z.object({ action: z.literal("move"), kind: z.enum(UNCOVERED_LISTS) }),
  z.object({ action: z.enum(["dismiss", "restore", "cover", "reopen"]) }),
]);
