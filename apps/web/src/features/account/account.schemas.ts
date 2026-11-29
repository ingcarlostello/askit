import { z } from "zod";
import { isTimeZone } from "@/utils/time-zone.utils";
import { TIME_ZONE_MAX_LENGTH } from "./account.constants";
import type { PreferencesInput } from "./account.types";

// Account's settings as the page sends them, whole (design 2j), checked before
// asking the API, which checks them again. A zone is an IANA name, or null for
// automatic.
export const preferencesSchema = z.object({
  locale: z.enum(["en", "es"]),
  time_zone: z.string().max(TIME_ZONE_MAX_LENGTH).refine(isTimeZone).nullable(),
  theme: z.enum(["light", "dark", "system"]),
  card_shadow: z.enum(["none", "typical", "optimized"]),
}) satisfies z.ZodType<PreferencesInput>;
