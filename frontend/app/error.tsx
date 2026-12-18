"use client";
import { RecallRope } from "@/components/drawings.tsx";
import { FeedbackLink } from "@/components/feedback_link.tsx";
import { SiteHeader } from "@/components/site_header.tsx";

// `retry` fetches the page from the server again; `reset` would only re-render what failed.
export default function ErrorPage({ retry }: { error: unknown; retry: () => void }) {
  return (
    <>
      <SiteHeader />
      <main className="oops">
        <RecallRope />
        <h1>Uh-oh, drop the recall rope!</h1>
        <p>
          That page failed to load. Something went wrong on our side, and it&apos;s probably
          brief.
        </p>
        <p>
          <button type="button" onClick={() => retry()}>
            Try again
          </button>
        </p>
        <p className="note">
          Still failing? <FeedbackLink title="Page failed to load">Tell us on GitHub</FeedbackLink>
          .
        </p>
      </main>
    </>
  );
}
