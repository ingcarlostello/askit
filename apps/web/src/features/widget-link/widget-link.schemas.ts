import { z } from "zod";
import { PUBLIC_SLUG_MAX_LENGTH, PUBLIC_SLUG_MIN_LENGTH, PUBLIC_SLUG_PATTERN } from "@/lib/site.constants";

// The link's address as the owner types it, checked with the API's rules
// before asking it (plan, 8.2). Capitals are made lowercase for them.
export const linkAddressSchema = z
  .string()
  .trim()
  .toLowerCase()
  .min(PUBLIC_SLUG_MIN_LENGTH)
  .max(PUBLIC_SLUG_MAX_LENGTH)
  .regex(PUBLIC_SLUG_PATTERN);

// The link's switch.
export const linkEnabledSchema = z.boolean();
