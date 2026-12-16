"use client";
import { RecallRope } from "@/components/drawings.tsx";
import { FeedbackLink } from "@/components/feedback_link.tsx";
import { SiteHeader } from "@/components/site_header.tsx";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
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
          <button type="button" onClick={() => reset()}>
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
