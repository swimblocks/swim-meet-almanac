import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="app-header">
      <Link className="brand" href="/">
        Swim Meet Almanac
      </Link>
      <nav aria-label="Site">
        <Link href="/">Meets</Link>
      </nav>
    </header>
  );
}
