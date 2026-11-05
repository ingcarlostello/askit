// The locale of a dashboard page's path ("/es/documents" → "es"), including the
// pages under a section ("/en/conversations/0b6c"), or null for any other path.
export function dashboardPathLocale(
  pathname: string,
  locales: readonly string[],
  dashboardPaths: readonly string[],
): string | null {
  const [, locale, ...rest] = pathname.split("/");
  if (!locale || !locales.includes(locale)) return null;

  const path = `/${rest.join("/")}`;
  const isDashboard = dashboardPaths.some((base) => path === base || path.startsWith(`${base}/`));
  return isDashboard ? locale : null;
}
