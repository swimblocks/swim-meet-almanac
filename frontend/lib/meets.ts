// Reading Meets from the API, and what the pages show about them.
import type { Meet } from "@swimblocks/almanac-api";
import type { Client } from "openapi-fetch";
import type { paths } from "@swimblocks/almanac-api";
import { slugFilter, type Toggle } from "./filters.ts";

type Api = Client<paths>;

const PAGE_SIZE = 1000;
// A season has a few hundred meets; this only stops a server that never ends the list.
const MAX_PAGES = 100;

export class ApiError extends Error {}

// Every Meet matching `filter`, in start-date order.
export async function listMeets(api: Api, filter: string): Promise<Meet[]> {
  const meets: Meet[] = [];
  let page_token: string | undefined;
  for (let page = 0; ; page++) {
    if (page === MAX_PAGES) throw new ApiError(`ListMeets gave more than ${MAX_PAGES} pages`);
    const { data, response } = await api.GET("/v1/meets", {
      params: { query: { filter, max_page_size: PAGE_SIZE, page_token } },
    });
    if (!data) throw new ApiError(`ListMeets answered ${response.status}`);
    meets.push(...(data.results ?? []));
    page_token = data.next_page_token || undefined;
    if (!page_token) break;
  }
  return meets;
}

// The Meet a website URL names, by its slug or one it used to have.
export async function findMeet(api: Api, slug: string): Promise<Meet | null> {
  if (!/^[a-z0-9][a-z0-9-]{0,199}$/.test(slug)) return null;
  const { data, response } = await api.GET("/v1/meets", {
    params: { query: { filter: slugFilter(slug), max_page_size: 1 } },
  });
  if (!data) throw new ApiError(`ListMeets answered ${response.status}`);
  return data.results?.[0] ?? null;
}

export const SWIMMING_CA_MEET = "https://almanac.swimblocks.org/identifiers/swimming-ca-meet";

// The meet's page on swimming.ca, its official page, when it has one.
export function officialPage(meet: Meet): { id: string; url: string } | null {
  const id = meet.identifiers?.find((i) => i.system === SWIMMING_CA_MEET)?.value;
  if (!id || !/^\d+$/.test(id)) return null;
  return { id, url: `https://www.swimming.ca/swim-meet/${id}/` };
}

export interface Badge {
  label: string;
  tone: "planned" | "listed" | "sanctioned" | "gone" | "away";
  // The weekend list's filter the badge stands for, if it has one.
  toggle?: Toggle;
}

const STATE_BADGES: Record<string, Badge> = {
  PLANNED: { label: "Planned", tone: "planned", toggle: { name: "status", value: "PLANNED" } },
  LISTED: { label: "Listed", tone: "listed", toggle: { name: "status", value: "LISTED" } },
  SANCTIONED: {
    label: "Sanctioned",
    tone: "sanctioned",
    toggle: { name: "status", value: "SANCTIONED" },
  },
  COMPLETED: { label: "Completed", tone: "gone", toggle: { name: "status", value: "COMPLETED" } },
  CANCELLED: { label: "Cancelled", tone: "gone", toggle: { name: "status", value: "CANCELLED" } },
  REPLACED: { label: "Replaced", tone: "gone" },
};

export function badges(meet: Meet): Badge[] {
  const result: Badge[] = [];
  const state = meet.state && STATE_BADGES[meet.state];
  if (state) result.push(state);
  if (meet.scope === "OUT_OF_PROVINCE" || meet.scope === "OUT_OF_COUNTRY") {
    result.push({
      label: meet.scope === "OUT_OF_PROVINCE" ? "Out of province" : "Out of country",
      tone: "away",
      toggle: { name: "scope", value: meet.scope },
    });
  }
  return result;
}

// Known only from clubs' schedules, outside the regions we track: the bare-bones page.
export function isOutOfScope(meet: Meet): boolean {
  return meet.scope === "OUT_OF_PROVINCE" || meet.scope === "OUT_OF_COUNTRY";
}

export function course(meet: Meet): string | null {
  return meet.course && meet.course !== "COURSE_UNSPECIFIED" ? meet.course : null;
}

// "Barrie · Pool · SCM · host Barrie Trojan Swim Club"
export function summary(meet: Meet): string {
  return [meet.location, meet.pool, course(meet), meet.host_name && `host ${meet.host_name}`]
    .filter(Boolean)
    .join(" · ");
}
