import { z } from "zod";
import { DEFAULT_VIEW, GROUP_STATUSES, PERIODS, UNCOVERED_LISTS } from "./uncovered.constants";

// The section's view in the URL (rules, 11), checked at the boundary: a value
// it doesn't know is the default one, as if it weren't there.
export const uncoveredViewSchema = z.object({
  list: z.enum(UNCOVERED_LISTS).catch(DEFAULT_VIEW.list),
  status: z.enum(GROUP_STATUSES).catch(DEFAULT_VIEW.status),
  period: z.enum(PERIODS).catch(DEFAULT_VIEW.period),
});
