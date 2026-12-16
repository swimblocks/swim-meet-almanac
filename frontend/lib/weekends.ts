// Grouping a season's meets by weekend, empty weekends included.
import type { Meet } from "@swimblocks/almanac-api";
import { addDays, fromCivil, iso } from "./dates.ts";
import type { Season } from "./season.ts";

export interface Weekend {
  saturday: Date;
  // The days the heading spans: Saturday and Sunday, stretched to the meets in it.
  first: Date;
  last: Date;
  meets: Meet[];
  // Meets that started in an earlier weekend and are still on in this one.
  continuing: Meet[];
  past: boolean;
}

// The Saturday of the weekend a meet starting on `date` belongs to: the coming Saturday for
// Monday to Saturday, the day before for Sunday.
export function weekendOf(date: Date): Date {
  const weekday = date.getUTCDay();
  return addDays(date, weekday === 0 ? -1 : 6 - weekday);
}

function byStart(a: Meet, b: Meet): number {
  const start = (meet: Meet) => fromCivil(meet.start_date)?.getTime() ?? 0;
  return start(a) - start(b) || (a.name ?? "").localeCompare(b.name ?? "");
}

// Every weekend of `season`, each with the meets that start in it, and the meets with no
// start date.
export function weekends(
  meets: Meet[],
  season: Season,
  today: Date,
): { weekends: Weekend[]; undated: Meet[] } {
  const groups = new Map<string, Meet[]>();
  const undated: Meet[] = [];
  for (const meet of meets) {
    const start = fromCivil(meet.start_date);
    if (!start) {
      undated.push(meet);
      continue;
    }
    const key = iso(weekendOf(start));
    groups.set(key, [...(groups.get(key) ?? []), meet]);
  }

  const dated = meets.filter((meet) => fromCivil(meet.start_date)).sort(byStart);
  const result: Weekend[] = [];
  const lastSaturday = weekendOf(season.end);
  for (let saturday = weekendOf(season.start); saturday <= lastSaturday; ) {
    const sunday = addDays(saturday, 1);
    const inWeekend = (groups.get(iso(saturday)) ?? []).sort(byStart);
    let first = saturday;
    let last = sunday;
    for (const meet of inWeekend) {
      const start = fromCivil(meet.start_date)!;
      const end = fromCivil(meet.end_date) ?? start;
      if (start < first) first = start;
      if (end > last) last = end;
    }
    const continuing = dated.filter((meet) => {
      const start = fromCivil(meet.start_date)!;
      const end = fromCivil(meet.end_date) ?? start;
      return weekendOf(start) < saturday && end >= saturday;
    });
    result.push({ saturday, first, last, meets: inWeekend, continuing, past: last < today });
    saturday = addDays(saturday, 7);
  }
  return { weekends: result, undated: undated.sort(byStart) };
}
