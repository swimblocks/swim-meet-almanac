// The weekend list's search and filters, as a ListMeets filter (AEP-160, CEL). Every choice is
// checked against the values the page offers, and the search text is quoted, so nothing a
// visitor types becomes part of the expression.
import { iso } from "./dates.ts";
import type { Season } from "./season.ts";

export const COURSES = { SCM: "SCM", LCM: "LCM", SCY: "SCY" } as const;
export const STATUSES = {
  PLANNED: "Planned",
  LISTED: "Listed",
  SANCTIONED: "Sanctioned",
  COMPLETED: "Completed",
  CANCELLED: "Cancelled",
} as const;
export const PROVINCES = { "CA-ON": "Ontario" } as const;

export interface Choices {
  q?: string;
  course?: keyof typeof COURSES;
  status?: keyof typeof STATUSES;
  province?: keyof typeof PROVINCES;
}

type Params = Record<string, string | string[] | undefined>;

function one(params: Params, name: string): string | undefined {
  const value = params[name];
  return (Array.isArray(value) ? value[0] : value)?.trim() || undefined;
}

function pick<T extends object>(options: T, value: string | undefined): keyof T | undefined {
  return value !== undefined && Object.hasOwn(options, value) ? (value as keyof T) : undefined;
}

export function choicesFromParams(params: Params): Choices {
  return {
    q: one(params, "q")?.slice(0, 100),
    course: pick(COURSES, one(params, "course")),
    status: pick(STATUSES, one(params, "status")),
    province: pick(PROVINCES, one(params, "province")),
  };
}

// A CEL string literal.
export function quote(text: string): string {
  return `"${text.replace(/\\/g, "\\\\").replace(/"/g, '\\"').replace(/[\r\n]/g, " ")}"`;
}

export function meetFilter(season: Season, choices: Choices): string {
  const terms = [
    `start_date >= ${quote(iso(season.start))}`,
    `start_date <= ${quote(iso(season.end))}`,
  ];
  if (choices.q) {
    const q = quote(choices.q);
    terms.push(
      `(name.contains(${q}) || host_name.contains(${q}) || pool.contains(${q}) || location.contains(${q}))`,
    );
  }
  if (choices.course) terms.push(`course == ${quote(choices.course)}`);
  if (choices.status) terms.push(`state == ${quote(choices.status)}`);
  if (choices.province) terms.push(`province == ${quote(choices.province)}`);
  return terms.join(" && ");
}

export function slugFilter(slug: string): string {
  const quoted = quote(slug);
  return `slug == ${quoted} || ${quoted} in previous_slugs`;
}
