// A meet's page, at /meets/<slug>. An old slug redirects to the current one.
import type { Metadata } from "next";
import { notFound, permanentRedirect } from "next/navigation";
import { cache } from "react";
import { MeetView } from "@/components/meet_view.tsx";
import { SiteHeader } from "@/components/site_header.tsx";
import { almanac } from "@/lib/api.ts";
import { fromCivil, longRange } from "@/lib/dates.ts";
import { meetPage } from "@/lib/pages.ts";

export const dynamic = "force-dynamic";

type Props = { params: Promise<{ slug: string }> };

// One API call per request, shared by the metadata and the page.
const load = cache((slug: string) => meetPage(almanac(), slug));

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const page = await load((await params).slug);
  if (!page || !("meet" in page)) return {};
  const { meet } = page;
  const start = fromCivil(meet.start_date);
  const description = [start && longRange(start, fromCivil(meet.end_date)), meet.host_name]
    .filter(Boolean)
    .join(" · ");
  return {
    title: meet.name,
    description,
    openGraph: { title: meet.name, description, type: "website" },
  };
}

export default async function MeetPage({ params }: Props) {
  const page = await load((await params).slug);
  if (!page) notFound();
  if ("redirect" in page) permanentRedirect(page.redirect);
  return (
    <>
      <SiteHeader />
      <main>
        <MeetView meet={page.meet} />
      </main>
    </>
  );
}
