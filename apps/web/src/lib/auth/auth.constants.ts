// Dashboard sign-in routes, without the locale prefix. They live in
// src/app/[locale]/(auth); Clerk gets them with the locale added.
export const SIGN_IN_PATH = "/sign-in";
export const SIGN_UP_PATH = "/sign-up";
// Where an owner lands after signing in: the only dashboard section so far.
export const DASHBOARD_HOME_PATH = "/documents";
