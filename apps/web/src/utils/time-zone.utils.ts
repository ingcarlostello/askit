// A time zone name the platform knows ("America/Bogota"), for a value that
// comes from outside, like a cookie.
export function isTimeZone(value: string): boolean {
  if (!value) return false;
  try {
    return new Intl.DateTimeFormat("en", { timeZone: value }).resolvedOptions().timeZone.length > 0;
  } catch {
    // Intl turns down a name it doesn't know with a RangeError.
    return false;
  }
}

// A cookie's decoded value from a Cookie header or `document.cookie`; null
// when it isn't there.
export function cookieValue(cookies: string, name: string): string | null {
  const pair = cookies.split("; ").find((candidate) => candidate.startsWith(`${name}=`));
  return pair === undefined ? null : decodeURIComponent(pair.slice(name.length + 1));
}
