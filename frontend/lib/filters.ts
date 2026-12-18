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
export const SCOPES = {
  IN_PROVINCE: "In province",
  OUT_OF_PROVINCE: "Out of province",
  OUT_OF_COUNTRY: "Out of country",
} as const;

export interface Choices {
  q?: string;
  course?: keyof typeof COURSES;
  status?: keyof typeof STATUSES;
  province?: keyof typeof PROVINCES;
  scope?: keyof typeof SCOPES;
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
    scope: pick(SCOPES, one(params, "scope")),
  };
}

// A CEL string literal.
export function quote(text: string): string {
  return `"${text.replace(/\\/g, "\\\\").replace(/"/g, '\\"').replace(/[\r\n]/g, " ")}"`;
}

export function meetFilter(season: Season, choices: Choices): string {
  return [
    `start_date >= ${quote(iso(season.start))}`,
    `start_date <= ${quote(iso(season.end))}`,
    ...choiceTerms(choices),
  ].join(" && ");
}

// The meets with no start date that match the choices. A Meet without the date matches no
// comparison (AEP-160 subset in ListMeetsRequest), so `!(start_date >= …)` is true only for
// them.
export function undatedFilter(choices: Choices): string {
  return [`!(start_date >= "0001-01-01")`, ...choiceTerms(choices)].join(" && ");
}

function choiceTerms(choices: Choices): string[] {
  const terms: string[] = [];
  if (choices.q) {
    const q = quote(choices.q);
    terms.push(
      `(name.contains(${q}) || host_name.contains(${q}) || pool.contains(${q}) || location.contains(${q}))`,
    );
  }
  if (choices.course) terms.push(`course == ${quote(choices.course)}`);
  if (choices.status) terms.push(`state == ${quote(choices.status)}`);
  if (choices.province) terms.push(`province == ${quote(choices.province)}`);
  if (choices.scope) terms.push(`scope == ${quote(choices.scope)}`);
  return terms;
}

export function slugFilter(slug: string): string {
  const quoted = quote(slug);
  return `slug == ${quoted} || ${quoted} in previous_slugs`;
}

// The weekend list's URL for a season and choices, plus any other parameters.
export function listHref(season: Season, choices: Choices, extra: Record<string, string> = {}): string {
  const query = new URLSearchParams({ season: String(season.year) });
  for (const [name, value] of Object.entries({ ...choices, ...extra })) {
    if (value) query.set(name, value);
  }
  return `/?${query}`;
}

// A choice a badge stands for, so it can be turned on and off from the list.
export interface Toggle {
  name: "status" | "scope";
  value: string;
}

// The list with `toggle` turned on, or off when it already is.
export function toggleHref(
  season: Season,
  choices: Choices,
  toggle: Toggle,
  extra: Record<string, string> = {},
): string {
  const on = choices[toggle.name] === toggle.value;
  return listHref(season, { ...choices, [toggle.name]: on ? undefined : toggle.value }, extra);
}
