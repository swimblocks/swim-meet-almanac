import { describe, expect, it } from "vitest";
import { day, longDate, longRange, shortRange, today, weekdayRange } from "@/lib/dates.ts";

describe("dates", () => {
  it("formats ranges as the prototypes do", () => {
    expect(shortRange(day(2026, 12, 4), day(2026, 12, 6))).toBe("Dec 4–6");
    expect(shortRange(day(2027, 4, 29), day(2027, 5, 2))).toBe("Apr 29–May 2");
    expect(shortRange(day(2026, 12, 5), day(2026, 12, 5))).toBe("Dec 5");
    expect(weekdayRange(day(2026, 12, 5), day(2026, 12, 6))).toBe("Sat Dec 5 – Sun Dec 6");
    expect(longRange(day(2026, 12, 5), day(2026, 12, 6))).toBe("Sat Dec 5 – Sun Dec 6, 2026");
    expect(longRange(day(2026, 12, 30), day(2027, 1, 2))).toBe(
      "Wed Dec 30, 2026 – Sat Jan 2, 2027",
    );
  });

  it("takes today in Toronto", () => {
    // 02:00 UTC on Dec 5 is still Dec 4 in Toronto.
    expect(today(new Date("2026-12-05T02:00:00Z"))).toEqual(day(2026, 12, 4));
    expect(longDate("2026-11-10T03:00:00Z")).toBe("Nov 9, 2026");
  });
});
