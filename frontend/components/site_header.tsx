import Link from "next/link";
import type { Season } from "@/lib/season.ts";

export function SiteHeader({ season }: { season?: Season }) {
  return (
    <header className="app-header">
      <Link className="brand" href="/">
        Swim Meet Almanac {season && <small>{season.label} season</small>}
      </Link>
      <nav aria-label="Site">
        <Link href="/">Weekends</Link>
      </nav>
    </header>
  );
}
