type ReadableHeaders = Pick<Headers, "get">;

// The visitor's IP from the incoming request. On Vercel, x-real-ip and
// x-forwarded-for are set by the platform, which overwrites any value the
// client sends, so they can't be spoofed.
export function getClientIp(requestHeaders: ReadableHeaders): string | undefined {
  const realIp = requestHeaders.get("x-real-ip")?.trim();
  if (realIp) return realIp;
  const firstForwarded = requestHeaders.get("x-forwarded-for")?.split(",")[0]?.trim();
  return firstForwarded || undefined;
}
