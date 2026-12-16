// The meet page's body. A meet known only from clubs' schedules outside the regions we track
// gets the bare-bones version: what the clubs say, and no meet package section.
import type { Meet } from "@swimblocks/almanac-api";
import { fromCivil, longDate, longRange } from "@/lib/dates.ts";
import { badges, course, isOutOfScope, officialPage } from "@/lib/meets.ts";
import { Badges } from "./badges.tsx";

export function MeetView({ meet }: { meet: Meet }) {
  const start = fromCivil(meet.start_date);
  const official = officialPage(meet);
  const outOfScope = isOutOfScope(meet);
  const changed = longDate(meet.update_time);
  const pool = [meet.pool, course(meet)].filter(Boolean).join(" · ");

  return (
    <article>
      <h1>{meet.name}</h1>
      <div>
        <Badges badges={badges(meet)} />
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
        {meet.host_name && (
          <>
            <dt>Host</dt>
            <dd>{meet.host_name}</dd>
          </>
        )}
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
