import Link from "next/link";
import { EmptyLane } from "@/components/drawings.tsx";
import { FeedbackLink } from "@/components/feedback_link.tsx";
import { SiteHeader } from "@/components/site_header.tsx";

export default function NotFound() {
  return (
    <>
      <SiteHeader />
      <main className="oops">
        <EmptyLane />
        <h1>That lane&apos;s empty</h1>
        <p>The page you were looking for no-showed.</p>
        <p>
          Meets are sometimes renamed, so it may be here under another name. Search for it, or{" "}
          <Link href="/">see this weekend&apos;s meets</Link>.
        </p>
        <form className="toolbar" role="search" action="/" method="get">
          <input type="search" name="q" placeholder="Search meets, hosts, pools…" aria-label="Search" />
          <button type="submit">Search</button>
        </form>
        <p className="note">
          Think it should be here?{" "}
          <FeedbackLink title="Page not found">Tell us on GitHub</FeedbackLink>.
        </p>
      </main>
    </>
  );
}
