import { describe, expect, it } from "vitest";
import { day, iso } from "@/lib/dates.ts";
import { season, seasonFromParam, seasonOf } from "@/lib/season.ts";
import { weekendOf, weekends } from "@/lib/weekends.ts";
import { EARLY, GLACIERS, HICKEN, MURRAY_DRUDGE } from "./fake_api.ts";

describe("seasons", () => {
  it("run Sep 1 to Aug 31", () => {
    expect(seasonOf(day(2026, 12, 4)).label).toBe("2026–27");
    expect(seasonOf(day(2027, 8, 31)).year).toBe(2026);
    expect(seasonOf(day(2027, 9, 1)).year).toBe(2027);
    expect(seasonFromParam("2025", season(2026)).year).toBe(2025);
    expect(seasonFromParam("nonsense", season(2026)).year).toBe(2026);
  });
});

describe("weekends", () => {
  it("puts a meet in the weekend it starts in", () => {
    expect(iso(weekendOf(day(2026, 12, 4)))).toBe("2026-12-05"); // Friday
    expect(iso(weekendOf(day(2026, 12, 6)))).toBe("2026-12-05"); // Sunday
    expect(iso(weekendOf(day(2027, 3, 4)))).toBe("2027-03-06"); // Thursday
  });

  it("lists every weekend of the season, empty ones included", () => {
    const meets = [HICKEN, MURRAY_DRUDGE, GLACIERS, EARLY, { name: "Someday" }];
    const result = weekends(meets, season(2026), day(2026, 12, 4));
    expect(result.weekends).toHaveLength(53);
    expect(iso(result.weekends[0].saturday)).toBe("2026-09-05");

    const december = result.weekends.find((w) => iso(w.saturday) === "2026-12-05")!;
    expect(december.meets.map((m) => m.name)).toEqual(["Murray Drudge Invitational"]);
    expect(iso(december.first)).toBe("2026-12-04"); // stretched to the meet's Friday
    expect(december.past).toBe(false);

    const empty = result.weekends.find((w) => iso(w.saturday) === "2026-12-12")!;
    expect(empty.meets).toEqual([]);

    const october = result.weekends.find((w) => iso(w.saturday) === "2026-10-03")!;
    expect(october.past).toBe(true);

    expect(result.undated.map((m) => m.name)).toEqual(["Someday"]);
  });
});
