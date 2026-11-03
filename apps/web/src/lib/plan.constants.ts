// Plan 10.3: the single Pro plan and the free demo. Shared by the landing
// (pricing, FAQ) and the legal pages (terms). The price is in minor units
// (cents) so it is never a float.
export const PRO_PLAN = {
  priceMinor: 1999,
  currency: "USD",
  storageMb: 10,
  monthlyQuestions: 2000,
  demoQuestionsPerDay: 10,
  fileFormats: 7,
} as const;
