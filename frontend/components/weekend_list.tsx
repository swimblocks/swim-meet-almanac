// The main page's body: the search and filters, then the season's weekends with their meets.
import Link from "next/link";
import type { Meet } from "@swimblocks/almanac-api";
import { fromCivil, shortRange, weekdayRange } from "@/lib/dates.ts";
import {
  COURSES,
  PROVINCES,
  SCOPES,
  STATUSES,
  toggleHref,
  type Choices,
} from "@/lib/filters.ts";
import { badges, summary, type Badge } from "@/lib/meets.ts";
import { season as seasonOfYear, type Season } from "@/lib/season.ts";
import type { Weekend } from "@/lib/weekends.ts";
import { Badges } from "./badges.tsx";

export interface WeekendListProps {
  season: Season;
  choices: Choices;
  weekends: Weekend[];
  undated: Meet[];
  // Weekends before this one were left out; a link brings them back.
  earlierHidden: boolean;
  // The earlier weekends were asked for; searching and filtering keep them.
  past?: boolean;
  links: { earlier?: string; previousSeason: string; nextSeason: string };
}

type BadgeLink = (badge: Badge) => { href: string; on: boolean } | undefined;

function MeetRow({
  meet,
  link,
  continues = false,
}: {
  meet: Meet;
  link: BadgeLink;
  continues?: boolean;
}) {
  const start = fromCivil(meet.start_date);
  return (
    <div className={meet.state === "CANCELLED" ? "meet-row cancelled" : "meet-row"}>
      <span className="dates">{start ? shortRange(start, fromCivil(meet.end_date)) : "—"}</span>
      <span>
        <Link href={`/meets/${meet.slug}`}>{meet.name}</Link>
        <span className="sub">
          {continues && "Continues from an earlier weekend · "}
          {summary(meet)}
        </span>
      </span>
      <span>
        <Badges badges={badges(meet)} link={link} />
      </span>
    </div>
  );
}

function Select<T extends string>(props: {
  name: string;
  label: string;
  any: string;
  options: Record<T, string>;
  value?: T;
}) {
  return (
    <select name={props.name} aria-label={props.label} defaultValue={props.value ?? ""}>
      <option value="">{props.any}</option>
      {(Object.entries(props.options) as [T, string][]).map(([value, label]) => (
        <option key={value} value={value}>
          {label}
        </option>
      ))}
    </select>
  );
}

export function WeekendList(props: WeekendListProps) {
  const { season, choices, weekends, undated, links } = props;
  const filtered = Boolean(
    choices.q || choices.course || choices.status || choices.province || choices.scope,
  );
  const link: BadgeLink = (badge) =>
    badge.toggle && {
      href: toggleHref(season, choices, badge.toggle, props.past ? { past: "1" } : {}),
      on: choices[badge.toggle.name] === badge.toggle.value,
    };
  return (
    <>
      {/* Keyed by the choices, so the uncontrolled controls follow the URL when a badge
          link changes it without reloading the page. */}
      <form
        key={JSON.stringify([season.year, choices, props.past])}
        className="toolbar"
        method="get"
        action="/"
        role="search"
      >
        <input type="hidden" name="season" value={season.year} />
        {props.past && <input type="hidden" name="past" value="1" />}
        <input
          type="search"
          name="q"
          defaultValue={choices.q}
          placeholder="Search meets, hosts, pools…"
          aria-label="Search"
        />
        <Select
          name="province"
          label="Province"
          any="All provinces"
          options={PROVINCES}
          value={choices.province}
        />
        <Select name="course" label="Course" any="Any course" options={COURSES} value={choices.course} />
        <Select name="status" label="Status" any="Any status" options={STATUSES} value={choices.status} />
        <Select name="scope" label="Where" any="Anywhere" options={SCOPES} value={choices.scope} />
        <button type="submit">Search</button>
      </form>

      <nav className="season-bar" aria-label="Season">
        <Link href={links.previousSeason} rel="prev">
          ← {seasonOfYear(season.year - 1).label}
        </Link>
        <h1>{season.label} season</h1>
        <Link href={links.nextSeason} rel="next">
          {seasonOfYear(season.year + 1).label} →
        </Link>
      </nav>
      {props.earlierHidden && links.earlier && (
        <p className="note">
          <Link href={links.earlier}>Show earlier weekends</Link>
        </p>
      )}

      {weekends.map((weekend) =>
        filtered && weekend.meets.length + weekend.continuing.length === 0 ? null : (
          <section className="weekend" key={weekend.saturday.toISOString()}>
            <h2>
              {weekdayRange(weekend.first, weekend.last)}
              {weekend.past && <span className="note"> (past)</span>}
            </h2>
            {weekend.continuing.map((meet) => (
              <MeetRow key={meet.path ?? meet.slug} meet={meet} link={link} continues />
            ))}
            {weekend.meets.map((meet) => (
              <MeetRow key={meet.path ?? meet.slug} meet={meet} link={link} />
            ))}
            {weekend.meets.length + weekend.continuing.length === 0 && (
              <div className="empty">No meets known</div>
            )}
          </section>
        ),
      )}
      {filtered &&
        undated.length === 0 &&
        weekends.every((w) => w.meets.length + w.continuing.length === 0) && (
          <p className="empty">No meets match.</p>
        )}

      {undated.length > 0 && (
        <section className="weekend">
          <h2>Dates not known yet</h2>
          {undated.map((meet) => (
            <MeetRow key={meet.path ?? meet.slug} meet={meet} link={link} />
          ))}
        </section>
      )}
    </>
  );
}
