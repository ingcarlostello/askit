import { z } from "zod";
import { PUBLIC_SLUG_MAX_LENGTH, PUBLIC_SLUG_MIN_LENGTH, PUBLIC_SLUG_PATTERN } from "@/lib/site.constants";
import { isHexColor } from "@/utils/color.utils";
import { MAX_SITES, SITE_INPUT_MAX_LENGTH } from "./widget-link.constants";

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

// A logo the form sends (design 2f): a file. Its format and size are checked
// next, to say which is wrong, and the API checks its real content.
export const logoFileSchema = z.file();

// The widget's settings, saved together (design 2f). The API checks each
// site again and keeps its origin.
export const widgetSettingsSchema = z.object({
  enabled: z.boolean(),
  color: z.string().refine(isHexColor),
  position: z.enum(["left", "right"]),
  allowed_origins: z.array(z.string().max(SITE_INPUT_MAX_LENGTH)).max(MAX_SITES),
});
