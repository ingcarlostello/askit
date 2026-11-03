import { z } from "zod";
import { routing } from "@/i18n/routing";
import { BUSINESS_TYPES, EMAIL_MAX_LENGTH, NAME_MAX_LENGTH } from "./waitlist.constants";

// Each error message is a translation key under waitlist.errors.
export const joinWaitlistSchema = z.object({
  name: z
    .string()
    .trim()
    .min(1, { error: "nameRequired" })
    .max(NAME_MAX_LENGTH, { error: "nameTooLong" }),
  email: z
    .string()
    .trim()
    .max(EMAIL_MAX_LENGTH, { error: "emailInvalid" })
    .pipe(z.email({ error: "emailInvalid" })),
  businessType: z.enum(BUSINESS_TYPES).optional(),
  consent: z.literal(true, { error: "consentRequired" }),
  locale: z.enum(routing.locales),
});

export type JoinWaitlistInput = z.infer<typeof joinWaitlistSchema>;
