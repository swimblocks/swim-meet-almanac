// Calendar dates without times. A day is a Date at midnight UTC, so arithmetic never meets a
// daylight-saving change; "today" is the date in Toronto, the almanac's home.

export interface CivilDate {
  year?: number;
  month?: number;
  day?: number;
}

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
export const HOME_TIME_ZONE = "America/Toronto";

export function day(year: number, month: number, date: number): Date {
  return new Date(Date.UTC(year, month - 1, date));
}

// The API's date as a day, or null when it isn't a full date.
export function fromCivil(date: CivilDate | undefined): Date | null {
  if (!date?.year || !date.month || !date.day) return null;
  return day(date.year, date.month, date.day);
}

export function addDays(date: Date, days: number): Date {
  return new Date(date.getTime() + days * 86_400_000);
}

// `YYYY-MM-DD`, as the API's filters compare dates.
export function iso(date: Date): string {
  return date.toISOString().slice(0, 10);
}

export function today(now: Date = new Date()): Date {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: HOME_TIME_ZONE,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(now);
  const part = (type: string) => Number(parts.find((p) => p.type === type)?.value);
  return day(part("year"), part("month"), part("day"));
}

// "Dec 5"
export function short(date: Date): string {
  return `${MONTHS[date.getUTCMonth()]} ${date.getUTCDate()}`;
}

// "Sat Dec 5"
export function withWeekday(date: Date): string {
  return `${WEEKDAYS[date.getUTCDay()]} ${short(date)}`;
}

// "Dec 4–6", "Apr 29–May 2" or "Dec 5"
export function shortRange(start: Date, end: Date | null): string {
  if (!end || end.getTime() === start.getTime()) return short(start);
  if (end.getUTCMonth() === start.getUTCMonth()) return `${short(start)}–${end.getUTCDate()}`;
  return `${short(start)}–${short(end)}`;
}

// "Sat Dec 5 – Sun Dec 6"
export function weekdayRange(start: Date, end: Date): string {
  if (end.getTime() === start.getTime()) return withWeekday(start);
  return `${withWeekday(start)} – ${withWeekday(end)}`;
}

// "Sat Dec 5 – Sun Dec 6, 2026", or "Sat Dec 5, 2026"
export function longRange(start: Date, end: Date | null): string {
  const year = (date: Date) => date.getUTCFullYear();
  if (!end || end.getTime() === start.getTime()) return `${withWeekday(start)}, ${year(start)}`;
  if (year(start) !== year(end)) {
    return `${withWeekday(start)}, ${year(start)} – ${withWeekday(end)}, ${year(end)}`;
  }
  return `${withWeekday(start)} – ${withWeekday(end)}, ${year(end)}`;
}

// "Nov 9, 2026", from a timestamp, in Toronto.
export function longDate(timestamp: string | undefined): string | null {
  if (!timestamp) return null;
  const date = today(new Date(timestamp));
  return `${short(date)}, ${date.getUTCFullYear()}`;
}
