// The main page's body: the search and filters, then the season's weekends with their meets.
import Link from "next/link";
import type { Meet } from "@swimblocks/almanac-api";
import { fromCivil, shortRange, weekdayRange } from "@/lib/dates.ts";
import { COURSES, PROVINCES, STATUSES, type Choices } from "@/lib/filters.ts";
import { badges, summary } from "@/lib/meets.ts";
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
  links: { earlier?: string; previousSeason: string; nextSeason: string };
}

function MeetRow({ meet }: { meet: Meet }) {
  const start = fromCivil(meet.start_date);
  return (
    <div className={meet.state === "CANCELLED" ? "meet-row cancelled" : "meet-row"}>
      <span className="dates">{start ? shortRange(start, fromCivil(meet.end_date)) : "—"}</span>
      <span>
        <Link href={`/meets/${meet.slug}`}>{meet.name}</Link>
        <span className="sub">{summary(meet)}</span>
      </span>
      <span>
        <Badges badges={badges(meet)} />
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
  const filtered = Boolean(choices.q || choices.course || choices.status || choices.province);
  return (
    <>
      <form className="toolbar" method="get" action="/" role="search">
        <input type="hidden" name="season" value={season.year} />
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
        filtered && weekend.meets.length === 0 ? null : (
          <section className="weekend" key={weekend.saturday.toISOString()}>
            <h2>
              {weekdayRange(weekend.first, weekend.last)}
              {weekend.past && <span className="note"> (past)</span>}
            </h2>
            {weekend.meets.length === 0 ? (
              <div className="empty">No meets known</div>
            ) : (
              weekend.meets.map((meet) => <MeetRow key={meet.path ?? meet.slug} meet={meet} />)
            )}
          </section>
        ),
      )}
      {filtered && weekends.every((w) => w.meets.length === 0) && (
        <p className="empty">No meets match.</p>
      )}

      {undated.length > 0 && (
        <section className="weekend">
          <h2>Dates not known yet</h2>
          {undated.map((meet) => (
            <MeetRow key={meet.path ?? meet.slug} meet={meet} />
          ))}
        </section>
      )}
    </>
  );
}
