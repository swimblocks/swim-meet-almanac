// The meet page's body. A meet known only from clubs' schedules outside the regions we track
// gets the bare-bones version: what the clubs say, and no meet package section.
import type { Meet } from "@swimblocks/almanac-api";
import { fromCivil, longDate, longRange, today } from "@/lib/dates.ts";
import { listHref } from "@/lib/filters.ts";
import { badges, course, isOutOfScope, officialPage, type Badge } from "@/lib/meets.ts";
import { seasonOf } from "@/lib/season.ts";
import { Badges } from "./badges.tsx";

// Where a badge on the meet page leads: the weekend list of the meet's season, filtered by the
// badge, with the earlier weekends shown when the meet is over.
function badgeLink(meet: Meet, now: Date) {
  const start = fromCivil(meet.start_date);
  const end = fromCivil(meet.end_date) ?? start;
  const over = end !== null && end < today(now);
  return (badge: Badge) => {
    if (!badge.toggle) return undefined;
    const filter: Record<string, string> = { [badge.toggle.name]: badge.toggle.value };
    if (over) filter.past = "1";
    const href = start ? listHref(seasonOf(start), {}, filter) : `/?${new URLSearchParams(filter)}`;
    return { href, on: false };
  };
}

export function MeetView({ meet, now = new Date() }: { meet: Meet; now?: Date }) {
  const start = fromCivil(meet.start_date);
  const official = officialPage(meet);
  const outOfScope = isOutOfScope(meet);
  const changed = longDate(meet.update_time);
  const pool = [meet.pool, course(meet)].filter(Boolean).join(" · ");

  return (
    <article>
      <h1>{meet.name}</h1>
      <div>
        <Badges badges={badges(meet)} link={badgeLink(meet, now)} />
      </div>
      {meet.state === "CANCELLED" && <p className="notice">This meet is cancelled.</p>}

      {official && (
        <p className="official">
          <a href={official.url} rel="external">
            Official page on swimming.ca
          </a>
        </p>
      )}

      <dl className="kv">
        <dt>Dates</dt>
        <dd>{start ? longRange(start, fromCivil(meet.end_date)) : "Not known yet"}</dd>
        <dt>Host</dt>
        <dd>{meet.host_name || "Not known yet"}</dd>
        {pool && (
          <>
            <dt>Pool</dt>
            <dd>{pool}</dd>
          </>
        )}
        {meet.location && (
          <>
            <dt>Location</dt>
            <dd>{meet.location}</dd>
          </>
        )}
        {official && (
          <>
            <dt>swimming.ca</dt>
            <dd>
              <a href={official.url} rel="external">
                Meet #{official.id}
              </a>
            </dd>
          </>
        )}
        {changed && (
          <>
            <dt>Last change</dt>
            <dd>{changed}</dd>
          </>
        )}
      </dl>

      {outOfScope ? (
        <p className="note">
          We only know about this meet from the schedules of clubs that plan to attend. We
          don&apos;t track sources outside Ontario, so this page shows only what those schedules
          say.
        </p>
      ) : (
        <>
          <h3>Meet package and event files</h3>
          <p>
            We haven&apos;t found a copy of the meet package yet.
            {official && (
              <>
                {" "}
                The official one is on the{" "}
                <a href={official.url} rel="external">
                  meet&apos;s swimming.ca page
                </a>
                .
              </>
            )}
          </p>
        </>
      )}

      <h3>Clubs that say they&apos;re going</h3>
      <p className="note">Club attendance information is not available yet.</p>
    </article>
  );
}
