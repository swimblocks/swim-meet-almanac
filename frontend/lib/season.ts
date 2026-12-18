// A season runs Sep 1 to Aug 31, named by the year it starts: season 2026 is 2026–27.
import { day } from "./dates.ts";

export interface Season {
  year: number;
  start: Date;
  end: Date;
  label: string; // "2026–27"
}

export function season(year: number): Season {
  return {
    year,
    start: day(year, 9, 1),
    end: day(year + 1, 8, 31),
    label: `${year}–${String(year + 1).slice(-2)}`,
  };
}

export function seasonOf(date: Date): Season {
  const year = date.getUTCFullYear();
  return season(date.getUTCMonth() + 1 >= 9 ? year : year - 1);
}

// The season a `?season=2026` parameter names, or the current one.
export function seasonFromParam(param: string | undefined, current: Season): Season {
  const year = Number(param);
  if (!param || !Number.isInteger(year) || year < 2000 || year > 2100) return current;
  return season(year);
}
