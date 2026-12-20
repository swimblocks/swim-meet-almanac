// The pages rendered against a fake API, for the prototypes' scenarios.
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import ErrorPage from "@/app/error.tsx";
import NotFound from "@/app/not-found.tsx";
import { issueUrl } from "@/components/feedback_link.tsx";
import { MeetView } from "@/components/meet_view.tsx";
import { WeekendList } from "@/components/weekend_list.tsx";
import { meetPage, weekendPage } from "@/lib/pages.ts";
import { EARLY, ELITE, GLACIERS, HICKEN, MURRAY_DRUDGE, fakeApi } from "./fake_api.ts";

const NOW = new Date("2026-12-04T17:00:00Z");
const MEETS = [EARLY, MURRAY_DRUDGE, GLACIERS, HICKEN];

describe("the weekend list", () => {
  it("reads the season's meets as the anonymous user", async () => {
    const { api, requests } = fakeApi(MEETS);
    await weekendPage(api, {}, NOW);
    const request = requests[0];
    expect(request.headers.get("authorization")).toBe("Bearer id-token");
    expect(request.headers.get("x-serverless-authorization")).toBe("Bearer id-token");
    expect(request.headers.get("almanac-end-user")).toBe("anonymous");
    expect(new URL(request.url).searchParams.get("filter")).toBe(
      'start_date >= "2026-09-01" && start_date <= "2027-08-31"',
    );
  });

  it("shows meets by weekend from this weekend on, empty weekends included", async () => {
    const { api } = fakeApi(MEETS);
    const html = renderToStaticMarkup(<WeekendList {...await weekendPage(api, {}, NOW)} />);
    expect(html).toContain("Fri Dec 4 – Sun Dec 6");
    expect(html).toContain('href="/meets/2026-12-04-murray-drudge-invitational"');
    expect(html).toContain("SCM · host North York Aquatic Club");
    expect(html).toContain(
      '<a class="badge listed" title="Show only Listed" href="/?season=2026&amp;status=LISTED">Listed</a>',
    );
    expect(html).toContain("Sat Dec 12 – Sun Dec 13</h2><div class=\"empty\">No meets known");
    expect(html).toContain('href="/?season=2026&amp;scope=OUT_OF_PROVINCE">Out of province</a>');
    expect(html).toContain("Apr 29–May 2");
    expect(html).not.toContain("Fall Splash"); // an earlier weekend
    expect(html).toContain("Show earlier weekends");
    expect(html).toContain("<h1>2026–27 season</h1>");
    expect(html).toContain('href="/?season=2025">← 2025–26</a>');
  });

  it("shows earlier weekends when asked, marked past", async () => {
    const { api } = fakeApi(MEETS);
    const html = renderToStaticMarkup(
      <WeekendList {...await weekendPage(api, { past: "1" }, NOW)} />,
    );
    expect(html).toContain("Fall Splash");
    expect(html).toContain("(past)");
  });

  it("turns a badge's filter on from the list, and off again", async () => {
    const { api, requests } = fakeApi([MURRAY_DRUDGE]);
    const html = renderToStaticMarkup(
      <WeekendList {...await weekendPage(api, { status: "LISTED" }, NOW)} />,
    );
    expect(new URL(requests[0].url).searchParams.get("filter")).toContain('state == "LISTED"');
    expect(html).toContain(
      '<a class="badge listed on" aria-current="true" title="Show all, not only Listed" href="/?season=2026">Listed</a>',
    );
  });

  it("asks for the meets with no dates too, with the same choices", async () => {
    const { api, requests } = fakeApi([MURRAY_DRUDGE, { name: "Someday", slug: "someday" }]);
    const html = renderToStaticMarkup(
      <WeekendList {...await weekendPage(api, { course: "LCM" }, NOW)} />,
    );
    const filters = requests.map((r) => new URL(r.url).searchParams.get("filter"));
    expect(filters).toContain('!(start_date >= "0001-01-01") && course == "LCM"');
    expect(html).toContain("Dates not known yet");
    expect(html).toContain("Someday");
  });

  it("doesn't say nothing matches when only meets with no dates do", async () => {
    const { api } = fakeApi([MURRAY_DRUDGE, { name: "Someday", slug: "someday" }]);
    const html = renderToStaticMarkup(
      <WeekendList {...await weekendPage(api, { q: "Someday" }, NOW)} />,
    );
    expect(html).toContain("Someday");
    expect(html).not.toContain("No meets match.");
  });

  it("keeps the earlier weekends when searching or filtering from them", async () => {
    const { api } = fakeApi(MEETS);
    const html = renderToStaticMarkup(
      <WeekendList {...await weekendPage(api, { past: "1" }, NOW)} />,
    );
    expect(html).toContain('<input type="hidden" name="past" value="1"/>');
    expect(html).toContain("status=LISTED&amp;past=1");
  });

  it("hides empty weekends while searching", async () => {
    const { api } = fakeApi([HICKEN]);
    const html = renderToStaticMarkup(
      <WeekendList {...await weekendPage(api, { q: "Hicken" }, NOW)} />,
    );
    expect(html).not.toContain("No meets known");
    expect(html).toContain("Hicken Invitational");
  });
});

describe("the meet page", () => {
  it("shows a meet on swimming.ca with its official page", async () => {
    const { api } = fakeApi(MEETS);
    const page = await meetPage(api, MURRAY_DRUDGE.slug!);
    expect(page && "meet" in page).toBe(true);
    const html = renderToStaticMarkup(<MeetView meet={(page as { meet: never }).meet} />);
    expect(html).toContain("<h1>Murray Drudge Invitational</h1>");
    expect(html).toContain('href="https://www.swimming.ca/swim-meet/62658/"');
    expect(html).toContain("Official page on swimming.ca");
    expect(html).toContain("Fri Dec 4 – Sun Dec 6, 2026");
    expect(html).toContain("Nov 9, 2026");
    expect(html).toContain("haven&#x27;t found a copy of the meet package");
  });

  it("redirects an old slug to the current one", async () => {
    const { api } = fakeApi(MEETS);
    expect(await meetPage(api, "2027-04-30-hicken-invitational")).toEqual({ // gitleaks:allow (a meet slug, not a key)
      redirect: "/meets/2027-04-29-hicken-invitational",
    });
  });

  it("is not found for an unknown or malformed slug", async () => {
    const { api, requests } = fakeApi(MEETS);
    expect(await meetPage(api, "2030-01-01-nothing")).toBeNull();
    expect(await meetPage(api, 'x" || true')).toBeNull();
    expect(requests).toHaveLength(1);
  });

  it("marks a cancelled meet in the list and on its page", async () => {
    const { api } = fakeApi([ELITE]);
    const list = renderToStaticMarkup(<WeekendList {...await weekendPage(api, {}, NOW)} />);
    expect(list).toContain('<div class="meet-row cancelled">');
    expect(list).toContain('status=CANCELLED">Cancelled</a>');
    const page = renderToStaticMarkup(<MeetView meet={ELITE} />);
    expect(page).toContain("This meet is cancelled.");
  });

  it("shows the bare-bones page for a meet out of province", async () => {
    const html = renderToStaticMarkup(<MeetView meet={GLACIERS} />);
    expect(html).toContain("Gatineau, QC");
    expect(html).toContain("track this meet&#x27;s own sources");
    expect(html).not.toContain("Meet package");
  });

  it("links its badges to the season's list, filtered by them", () => {
    const html = renderToStaticMarkup(<MeetView meet={MURRAY_DRUDGE} now={NOW} />);
    expect(html).toContain('href="/?season=2026&amp;status=LISTED">Listed</a>');
    const over = renderToStaticMarkup(<MeetView meet={EARLY} now={NOW} />);
    expect(over).toContain('href="/?season=2026&amp;status=COMPLETED&amp;past=1">Completed</a>');
  });

  it("says when the host isn't known", () => {
    const html = renderToStaticMarkup(<MeetView meet={EARLY} />);
    expect(html).toContain("<dt>Host</dt><dd>Not known yet</dd>");
  });
});

describe("the not-found and error pages", () => {
  it("shows the empty lane, a search and a way to report it", () => {
    const html = renderToStaticMarkup(<NotFound />);
    expect(html).toContain("That lane&#x27;s empty");
    expect(html).toContain('name="q"');
    expect(html).toContain("https://github.com/swimblocks/swim-meet-almanac/issues/new?");
  });

  it("shows the recall rope, a retry and a way to report it", () => {
    const html = renderToStaticMarkup(<ErrorPage error={new Error("x")} retry={() => {}} />);
    expect(html).toContain("Uh-oh, drop the recall rope!");
    expect(html).toContain("Try again");
    expect(html).toContain("issues/new?");
  });

  it("reports the page's path and time, never its query", () => {
    const url = new URL(issueUrl("Page not found", "/meets/x", "2026-12-16T04:00:00.000Z"));
    expect(url.searchParams.get("title")).toBe("Page not found");
    expect(url.searchParams.get("body")).toContain("Page: `/meets/x`");
    expect(url.searchParams.get("body")).toContain("Time: 2026-12-16T04:00:00.000Z");
  });
});
