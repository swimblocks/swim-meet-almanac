// The main page: the season's meets by weekend.
import { SiteHeader } from "@/components/site_header.tsx";
import { WeekendList } from "@/components/weekend_list.tsx";
import { almanac } from "@/lib/api.ts";
import { weekendPage } from "@/lib/pages.ts";

export const dynamic = "force-dynamic";

export default async function Home({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const props = await weekendPage(almanac(), await searchParams);
  return (
    <>
      <SiteHeader season={props.season} />
      <main>
        <WeekendList {...props} />
      </main>
    </>
  );
}
