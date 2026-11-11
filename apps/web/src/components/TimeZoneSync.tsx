"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { TIME_ZONE_COOKIE } from "@/lib/time-zone.constants";
import { cookieValue } from "@/utils/time-zone.utils";

const ONE_YEAR_IN_SECONDS = 60 * 60 * 24 * 365;

// Tells the server the browser's time zone, so dates and times come out in the
// person's own (rules, 14): the dashboard's and the demo's. An effect, since
// only the browser knows it. Only when it changed, and then the page is drawn
// again with it: once on a first visit, and after a trip.
export function TimeZoneSync() {
  const router = useRouter();

  useEffect(() => {
    const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    if (cookieValue(document.cookie, TIME_ZONE_COOKIE) === zone) return;
    document.cookie = `${TIME_ZONE_COOKIE}=${encodeURIComponent(zone)}; path=/; max-age=${ONE_YEAR_IN_SECONDS}; samesite=lax`;
    router.refresh();
  }, [router]);

  return null;
}
