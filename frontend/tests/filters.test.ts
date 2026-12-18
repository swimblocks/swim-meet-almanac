import { describe, expect, it } from "vitest";
import { choicesFromParams, meetFilter, quote, slugFilter } from "@/lib/filters.ts";
import { season } from "@/lib/season.ts";

describe("filters", () => {
  it("limits the list to the season", () => {
    expect(meetFilter(season(2026), {})).toBe(
      'start_date >= "2026-09-01" && start_date <= "2027-08-31"',
    );
  });

  it("searches names, hosts, pools and locations", () => {
    const filter = meetFilter(season(2026), { q: "Trojan" });
    expect(filter).toContain('name.contains("Trojan") || host_name.contains("Trojan")');
  });

  it("keeps what a visitor types inside a quoted string", () => {
    expect(quote('a" || true || "')).toBe('"a\\" || true || \\""');
    expect(quote("back\\slash")).toBe('"back\\\\slash"');
  });

  it("accepts only the choices the page offers", () => {
    const choices = choicesFromParams({ course: "LCM", status: "DROP TABLE", province: "CA-ON" });
    expect(choices).toEqual({ q: undefined, course: "LCM", status: undefined, province: "CA-ON" });
    expect(meetFilter(season(2026), choices)).toContain('course == "LCM" && province == "CA-ON"');
    expect(choicesFromParams({ course: "constructor" }).course).toBeUndefined();
    expect(meetFilter(season(2026), choicesFromParams({ scope: "OUT_OF_PROVINCE" }))).toContain(
      'scope == "OUT_OF_PROVINCE"',
    );
  });

  it("finds a meet by its slug or an old one", () => {
    expect(slugFilter("2026-12-04-x")).toBe(
      'slug == "2026-12-04-x" || "2026-12-04-x" in previous_slugs',
    );
  });
});
