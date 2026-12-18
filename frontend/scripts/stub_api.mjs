// A stub almanac API for running the website without the real service: `npm run stub-api`.
// It answers ListMeets (`GET /v1/meets`) from a dozen fictional meets placed around today,
// matching the filters the website sends, and logs each request's filter. Anything else is
// 404. It checks no token, so any ALMANAC_ID_TOKEN will do.
//
//   PORT=4010 node scripts/stub_api.mjs
//
// Not the API: the real ListMeets evaluates any filter in its CEL subset; this reads only the
// shapes lib/filters.ts writes.
import http from "node:http";

const PORT = Number(process.env.PORT ?? 4010);
const SWIMMING_CA_MEET = "https://almanac.swimblocks.org/identifiers/swimming-ca-meet";
const DAY = 86_400_000;

// Today's calendar date on this machine, at midnight UTC so day arithmetic stays whole days.
const now = new Date();
const TODAY = new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));

// `YYYY-MM-DD` for the day `days` from today.
function isoFromToday(days) {
  return new Date(TODAY.getTime() + days * DAY).toISOString().slice(0, 10);
}

function civil(iso) {
  const [year, month, day] = iso.split("-").map(Number);
  return { year, month, day };
}

function slugify(text) {
  return text.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}

// The Saturday `weeks` weekends from this one, as days from today. This weekend's Saturday is
// the coming one, or yesterday on a Sunday, as the site groups weekends (lib/weekends.ts).
// The stub's meets are made up, so a weekend's shift around midnight wouldn't matter.
function saturday(weeks) {
  const weekday = TODAY.getUTCDay();
  return (weekday === 0 ? -1 : 6 - weekday) + 7 * weeks;
}

let count = 0;
function meet(startDays, lengthDays, name, fields = {}) {
  const start = isoFromToday(startDays);
  count += 1;
  return {
    path: `meets/stub${count}`,
    id: `stub${count}`,
    slug: `${start}-${slugify(name)}`,
    name,
    start_date: civil(start),
    end_date: civil(isoFromToday(startDays + lengthDays - 1)),
    province: "CA-ON",
    scope: "IN_PROVINCE",
    state: "PLANNED",
    update_time: new Date(TODAY.getTime() - 3 * DAY).toISOString(),
    ...fields,
  };
}

const MEETS = [
  meet(saturday(-3), 2, "Northgate Fall Classic", {
    host_name: "Northgate Swim Club",
    pool: "Northgate Aquatic Centre",
    location: "Northgate, ON",
    course: "SCM",
    state: "COMPLETED",
    identifiers: [{ system: SWIMMING_CA_MEET, value: "90001", use: "CANONICAL" }],
  }),
  meet(saturday(0) - 1, 3, "Lakeview Winter Invitational", {
    host_name: "Lakeview Aquatic Club",
    pool: "Lakeview Community Pool",
    location: "Lakeview, ON",
    course: "SCM",
    state: "SANCTIONED",
    identifiers: [{ system: SWIMMING_CA_MEET, value: "90002", use: "CANONICAL" }],
  }),
  meet(saturday(0), 1, "Riverside Novice Splash", {
    host_name: "Riverside Dolphins",
    course: "SCM",
    state: "LISTED",
    identifiers: [{ system: SWIMMING_CA_MEET, value: "90003", use: "CANONICAL" }],
  }),
  meet(saturday(0), 2, "Coupe des Glaciers", {
    location: "Gatineau, QC",
    province: "CA-QC",
    scope: "OUT_OF_PROVINCE",
  }),
  meet(saturday(2) - 1, 3, "Harbourfront Classic", {
    host_name: "Harbourfront Swim Team",
    pool: "Harbourfront 50m Pool",
    location: "Toronto, ON",
    course: "LCM",
    state: "SANCTIONED",
    identifiers: [{ system: SWIMMING_CA_MEET, value: "90004", use: "CANONICAL" }],
  }),
  meet(saturday(3), 1, "Maple Ridge Mini-Meet", { host_name: "Maple Ridge Marlins", course: "SCY" }),
  meet(saturday(4), 2, "Winter Sprint Open", {
    host_name: "Eastside Aquatics",
    course: "SCM",
    state: "CANCELLED",
    identifiers: [{ system: SWIMMING_CA_MEET, value: "90005", use: "CANONICAL" }],
  }),
  meet(saturday(6) - 1, 3, "Snowbelt Invitational", {
    host_name: "Snowbelt Swim Club",
    location: "Snowbelt, ON",
    course: "LCM",
    state: "LISTED",
  }),
  meet(saturday(7), 2, "Border Cities Classic", {
    location: "Buffalo, NY",
    province: "US-NY",
    scope: "OUT_OF_COUNTRY",
  }),
  meet(saturday(9) - 2, 4, "Provincial Age Group Championships", {
    host_name: "Provincial Section",
    pool: "Provincial Aquatic Centre",
    course: "SCM",
    state: "SANCTIONED",
    identifiers: [{ system: SWIMMING_CA_MEET, value: "90006", use: "CANONICAL" }],
  }),
  {
    path: "meets/stub-undated",
    id: "stub-undated",
    slug: "summer-time-trial",
    name: "Summer Time Trial",
    host_name: "Riverside Dolphins",
    course: "LCM",
    province: "CA-ON",
    scope: "IN_PROVINCE",
    state: "PLANNED",
  },
];

function iso(date) {
  if (!date) return undefined;
  const pad = (n) => String(n).padStart(2, "0");
  return `${date.year}-${pad(date.month)}-${pad(date.day)}`;
}

// A CEL string literal's text, unescaped.
function unquote(text) {
  return text.replace(/\\(.)/g, "$1");
}

const STRING = String.raw`"((?:[^"\\]|\\.)*)"`;

function matches(meet, filter) {
  const slug = new RegExp(`^slug == ${STRING}`).exec(filter);
  if (slug) {
    const wanted = unquote(slug[1]);
    return meet.slug === wanted || (meet.previous_slugs ?? []).includes(wanted);
  }
  const start = iso(meet.start_date);
  // A Meet without the date matches no comparison, so this is true only for undated ones.
  if (filter.startsWith("!(start_date") && start) return false;
  const from = new RegExp(`(?<!!\\()start_date >= ${STRING}`).exec(filter);
  if (from && !(start && start >= from[1])) return false;
  const to = new RegExp(`start_date <= ${STRING}`).exec(filter);
  if (to && !(start && start <= to[1])) return false;
  const text = new RegExp(`name\\.contains\\(${STRING}\\)`).exec(filter);
  if (text) {
    const q = unquote(text[1]).toLowerCase();
    const fields = [meet.name, meet.host_name, meet.pool, meet.location];
    if (!fields.some((value) => value?.toLowerCase().includes(q))) return false;
  }
  for (const field of ["course", "state", "province", "scope"]) {
    const equal = new RegExp(`(?<![a-z_])${field} == ${STRING}`).exec(filter);
    if (equal && meet[field] !== unquote(equal[1])) return false;
  }
  return true;
}

function byStart(a, b) {
  return (iso(a.start_date) ?? "9999").localeCompare(iso(b.start_date) ?? "9999");
}

http
  .createServer((request, response) => {
    const url = new URL(request.url ?? "/", "http://stub");
    const filter = url.searchParams.get("filter") ?? "";
    console.log(`${request.method} ${url.pathname} ${filter}`);
    if (request.method !== "GET" || url.pathname !== "/v1/meets") {
      response.writeHead(404, { "content-type": "application/json" }).end("{}");
      return;
    }
    const results = MEETS.filter((m) => matches(m, filter)).sort(byStart);
    response
      .writeHead(200, { "content-type": "application/json" })
      .end(JSON.stringify({ results, next_page_token: "" }));
  })
  // Only this machine: the stub checks no token.
  .listen(PORT, "127.0.0.1", () => console.log(`Stub almanac API on http://127.0.0.1:${PORT}`));
