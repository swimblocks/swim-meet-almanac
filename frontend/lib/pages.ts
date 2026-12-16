// What each page needs from the API, apart from rendering, so it can be tested with a fake.
import type { Meet, paths } from "@swimblocks/almanac-api";
import type { Client } from "openapi-fetch";
import type { WeekendListProps } from "@/components/weekend_list.tsx";
import { today as homeToday } from "./dates.ts";
import { choicesFromParams, listHref as href, meetFilter, undatedFilter } from "./filters.ts";
import { findMeet, listMeets } from "./meets.ts";
import { seasonFromParam, seasonOf } from "./season.ts";
import { weekends } from "./weekends.ts";

type Api = Client<paths>;
type Params = Record<string, string | string[] | undefined>;

export async function weekendPage(
  api: Api,
  params: Params,
  now: Date = new Date(),
): Promise<WeekendListProps> {
  const today = homeToday(now);
  const current = seasonOf(today);
  const season = seasonFromParam(params.season as string | undefined, current);
  const choices = choicesFromParams(params);
  // Meets with no dates belong to no season; the current season's list shows them.
  const isCurrent = season.year === current.year;
  const [meets, undated] = await Promise.all([
    listMeets(api, meetFilter(season, choices)),
    isCurrent ? listMeets(api, undatedFilter(choices)) : Promise.resolve([]),
  ]);
  const grouped = weekends([...meets, ...undated], season, today);

  // In the current season, start at this weekend unless asked for the earlier ones.
  const past = params.past === "1";
  const showEarlier = past || !isCurrent;
  const shown = showEarlier ? grouped.weekends : grouped.weekends.filter((w) => !w.past);
  return {
    season,
    choices,
    past,
    weekends: shown,
    undated: grouped.undated,
    earlierHidden: shown.length < grouped.weekends.length,
    links: {
      earlier: href(season, choices, { past: "1" }),
      previousSeason: href(seasonFromParam(String(season.year - 1), season), choices),
      nextSeason: href(seasonFromParam(String(season.year + 1), season), choices),
    },
  };
}

export type MeetPage = { meet: Meet } | { redirect: string } | null;

// The Meet a URL names; a redirect when it names it by an old slug.
export async function meetPage(api: Api, slug: string): Promise<MeetPage> {
  const meet = await findMeet(api, slug);
  if (!meet) return null;
  if (meet.slug && meet.slug !== slug) return { redirect: `/meets/${meet.slug}` };
  return { meet };
}
