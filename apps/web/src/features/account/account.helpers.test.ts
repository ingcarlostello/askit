import { describe, expect, it } from "vitest";
import { utcOffset, zoneGroups, zoneLabel } from "./account.helpers";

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
