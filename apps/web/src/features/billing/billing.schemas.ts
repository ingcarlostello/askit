import { z } from "zod";
import { routing } from "@/i18n/routing";

// What the browser sends: checked in each action before anything else (rules, 7).
export const startCheckoutSchema = z.object({
  // The box for the Pro terms, the data policy and the processing agreement.
  consent: z.literal(true),
  locale: z.enum(routing.locales),
});
export type StartCheckoutInput = z.infer<typeof startCheckoutSchema>;

// The checkout Polar sent the buyer back from, or none.
export const checkSetupSchema = z.object({ checkoutId: z.uuid().nullable() });
export type CheckSetupInput = z.infer<typeof checkSetupSchema>;
