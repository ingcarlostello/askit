import { describe, expect, it } from "vitest";
import {
  exportFailure,
  exportFileName,
  isPaying,
  nextTheme,
  themeInEffect,
  utcOffset,
  zoneGroups,
  zoneLabel,
} from "./account.helpers";

const JANUARY = new Date("2027-01-15T12:00:00Z");
const JULY = new Date("2027-07-15T12:00:00Z");

describe("zoneLabel", () => {
  it.each([
    ["America/Bogota", "Bogota (GMT-5)"],
    ["America/Argentina/Buenos_Aires", "Argentina / Buenos Aires (GMT-3)"],
    ["Asia/Kolkata", "Kolkata (GMT+5:30)"],
    ["UTC", "UTC (GMT+0)"],
  ])("reads %s as its place and offset", (zone, label) => {
    expect(zoneLabel(zone, JANUARY)).toBe(label);
  });
});

describe("utcOffset", () => {
  it("follows daylight saving at the moment it's asked", () => {
    expect(utcOffset("Europe/Madrid", JANUARY)).toBe("GMT+1");
    expect(utcOffset("Europe/Madrid", JULY)).toBe("GMT+2");
  });
});

describe("zoneGroups", () => {
  const zones = ["Europe/Madrid", "America/Mexico_City", "UTC", "America/Bogota", "Asia/Tokyo"];

  it("groups the zones by region in IANA's order, each by its label, and the rest last", () => {
    const groups = zoneGroups(zones, null, JANUARY);

    expect(groups.map(({ region }) => region)).toEqual(["America", "Asia", "Europe", "Other"]);
    expect(groups[0].zones).toEqual([
      { value: "America/Bogota", label: "Bogota (GMT-5)" },
      { value: "America/Mexico_City", label: "Mexico City (GMT-6)" },
    ]);
  });

  it("keeps the saved zone even when the platform no longer lists it", () => {
    const groups = zoneGroups(zones, "America/Godthab", JANUARY);

    expect(groups[0].zones.map(({ value }) => value)).toContain("America/Godthab");
  });
});

describe("exportFailure", () => {
  const now = Date.UTC(2026, 10, 29, 14, 5);

  it("waits as long as the API says past the 5 an hour", () => {
    const state = exportFailure({ code: "RATE_LIMITED", params: { retry_after_seconds: 1800 } }, now);

    expect(state).toEqual({ kind: "rateLimited", until: new Date(Date.UTC(2026, 10, 29, 14, 35)) });
  });

  it.each([{ code: "NETWORK_ERROR" }, { code: "RATE_LIMITED" }, { code: "UNEXPECTED_ERROR" }])(
    "takes $code as a failure to try again",
    (error) => {
      expect(exportFailure(error, now)).toEqual({ kind: "failed" });
    },
  );
});

describe("isPaying", () => {
  it.each([
    { kind: "active", nextChargeAt: "2026-12-10T09:00:00Z" },
    { kind: "ending", worksUntil: "2026-12-10T09:00:00Z", dataKeptUntil: null },
    { kind: "pastDue", failedAt: null, answersUntil: null, isStopped: false },
  ] as const)("says a $kind plan is canceled on deleting", (plan) => {
    expect(isPaying(plan)).toBe(true);
  });

  it.each([{ kind: "comp" }, { kind: "ended", endedAt: null, dataKeptUntil: "2026-12-10T09:00:00Z" }, null] as const)(
    "says nothing of %o",
    (plan) => {
      expect(isPaying(plan)).toBe(false);
    },
  );
});

describe("exportFileName", () => {
  it("keeps the name the API gives, in the person's language", () => {
    expect(exportFileName('attachment; filename="askit-datos-2026-11-29.zip"')).toBe("askit-datos-2026-11-29.zip");
  });

  it.each([null, "attachment", 'attachment; filename="../x.zip"'])("falls back to a plain name for %s", (header) => {
    expect(exportFileName(header)).toBe("askit.zip");
  });
});

describe("themeInEffect", () => {
  it.each([true, false])("keeps the account's own choice whatever the system says (dark system: %s)", (prefersDark) => {
    expect(themeInEffect("light", prefersDark)).toBe("light");
    expect(themeInEffect("dark", prefersDark)).toBe("dark");
  });

  it("follows the operating system's when the account does", () => {
    expect(themeInEffect("system", true)).toBe("dark");
    expect(themeInEffect("system", false)).toBe("light");
  });
});

describe("nextTheme", () => {
  it("switches to the other one of the theme shown", () => {
    expect(nextTheme("light", true)).toBe("dark");
    expect(nextTheme("dark", false)).toBe("light");
  });

  it("turns a system theme into the account's own choice, the opposite of what shows", () => {
    expect(nextTheme("system", true)).toBe("light");
    expect(nextTheme("system", false)).toBe("dark");
  });
});
