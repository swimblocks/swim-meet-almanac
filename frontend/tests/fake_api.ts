// A fake almanac API for the pages' tests: answers ListMeets from a list of Meets, matching
// filters the way the tests need, and keeps every request.
import { createAlmanacClient, type Meet } from "@swimblocks/almanac-api";

export function fakeApi(meets: Meet[]) {
  const requests: Request[] = [];
  const fetch: typeof globalThis.fetch = async (input, init) => {
    const request = new Request(input, init);
    requests.push(request);
    const url = new URL(request.url);
    if (url.pathname !== "/v1/meets") return new Response("{}", { status: 404 });
    const filter = url.searchParams.get("filter") ?? "";
    const slug = /^slug == "([^"]+)"/.exec(filter)?.[1];
    // Dated meets for a season's query, undated ones for the query that asks for them.
    const results = slug
      ? meets.filter((m) => m.slug === slug || m.previous_slugs?.includes(slug))
      : filter.startsWith("!(start_date")
        ? meets.filter((m) => !m.start_date)
        : meets.filter((m) => m.start_date);
    return Response.json({ results });
  };
  const api = createAlmanacClient({
    baseUrl: "https://almanac.test",
    idToken: () => "id-token",
    endUser: "anonymous",
    fetch,
  });
  return { api, requests };
}

export const MURRAY_DRUDGE: Meet = {
  path: "meets/m1",
  slug: "2026-12-04-murray-drudge-invitational",
  name: "Murray Drudge Invitational",
  start_date: { year: 2026, month: 12, day: 4 },
  end_date: { year: 2026, month: 12, day: 6 },
  host_name: "North York Aquatic Club",
  course: "SCM",
  province: "CA-ON",
  state: "LISTED",
  scope: "IN_PROVINCE",
  identifiers: [
    { system: "https://almanac.swimblocks.org/identifiers/swimming-ca-meet", value: "62658" },
  ],
  update_time: "2026-11-09T15:00:00Z",
};

export const HICKEN: Meet = {
  path: "meets/m2",
  slug: "2027-04-29-hicken-invitational",
  previous_slugs: ["2027-04-30-hicken-invitational"],
  name: "Hicken Invitational",
  start_date: { year: 2027, month: 4, day: 29 },
  end_date: { year: 2027, month: 5, day: 2 },
  host_name: "Mississauga Aquatic Club",
  course: "LCM",
  state: "SANCTIONED",
  scope: "IN_PROVINCE",
};

export const ELITE: Meet = {
  path: "meets/m5",
  slug: "2027-05-08-2027-elite-meet-in-the-6ix",
  name: "2027 Elite Meet in the 6ix",
  start_date: { year: 2027, month: 5, day: 8 },
  end_date: { year: 2027, month: 5, day: 8 },
  course: "LCM",
  state: "CANCELLED",
  scope: "IN_PROVINCE",
};

export const GLACIERS: Meet = {
  path: "meets/m3",
  slug: "2027-01-08-coupe-des-glaciers",
  name: "Coupe des Glaciers",
  start_date: { year: 2027, month: 1, day: 8 },
  end_date: { year: 2027, month: 1, day: 10 },
  location: "Gatineau, QC",
  state: "PLANNED",
  scope: "OUT_OF_PROVINCE",
};

export const EARLY: Meet = {
  path: "meets/m4",
  slug: "2026-10-03-fall-splash",
  name: "Fall Splash",
  start_date: { year: 2026, month: 10, day: 3 },
  end_date: { year: 2026, month: 10, day: 3 },
  state: "COMPLETED",
};
