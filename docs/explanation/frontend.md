# How the website works, and why

The website shows the almanac's meets by weekend, and a page for each meet. This page
explains how it is built and the decisions made while building it. The design it started
from is [0001](../design/0001-initial-design.md#frontend), a record of what was decided at
the time; the facts are in the [reference](../reference/frontend.md).

## Rendered on the server, from the API

The website is a Next.js app whose pages are server components. Each request reads what it
needs from the almanac API, through the generated TypeScript client, and the visitor gets
finished HTML. Next.js's JavaScript follows, for moving between pages and the error page's
**Try again**, but a page reads in full without it.

That is for the people who use it. A meet page is usually opened from a link in a club's
email or chat, often on a phone: it should appear at once, and its title and dates should
show in the link's preview, which only server-rendered HTML gives. The search and filters
are a plain form that reloads the list, so they work without JavaScript too, and the API's
ListMeets filter does the searching.

It also keeps the website replaceable. It uses only the API's read methods, as any other
reader could, and has no database, cache or state of its own. Anyone could write another
website against the same API.

A few consequences:

- **The site calls as itself, for `anonymous`.** It has its own identity, with an ID token
  from the platform it runs on, and names the anonymous user as the end user. It reads what
  any visitor may read, and when the API gains sign-in, a signed-in visitor can be named
  instead.
- **Every page is rendered on request.** The data changes at most hourly, so caching belongs
  in front of the site, at the edge, where it can be tuned without a release
  ([playbook](../playbooks/deploy-the-website.md)).
- **What a page needs from the API is apart from how it looks.** `lib/pages.ts` turns a
  request into what the page shows, and the tests run it, and the rendered pages, against a
  fake API. They never need a live service.
- **Nothing a visitor types becomes code.** A search is quoted as a CEL string, and each
  filter's value must be one the page offers, so the filter the site sends is always one it
  wrote.
- **Only Cloudflare reaches it.** The service must take unauthenticated requests, since
  visitors come through Cloudflare, so Cloudflare adds a secret header to each request it
  forwards and the site (`proxy.ts`) refuses any request without it. The caching, and any
  protection Cloudflare gives, can't be gone around through the service's own address.
- **A visitor's search stays private.** The logs record each API call's path, status and
  time, never its query, and nothing else about the visitor.

## Built to the prototypes, not from them

The prototypes in [`prototypes/`](../../prototypes/README.md) are the agreed UX: what each
page shows and how it reads. The website matches their layout and content, not their
pixels, and shares no code with them, so the prototypes can be rewritten freely to try the
next idea. A change to what a page shows starts in its prototype.

## The weekend list

A swimming family plans by weekend, so the main page groups a season's meets by weekend,
starting at this one. Weekends with no meets still appear, with "No meets known", because
knowing a weekend is free is part of the use. A meet that runs over two weekends is listed
under each, so it isn't missed when looking at the later one.

A season runs September to August, as clubs plan. Meets whose dates aren't known yet belong
to no season, so the current season's list shows them at the end.

The season bar stays at the top of the window while the list scrolls, so it is always clear
which season is shown. A meet's badges are links that turn their filter on and off, which
is the quickest way to see, say, every sanctioned meet.

## The error pages

A visitor who reaches a missing page or a failed one gets a page in the site's own voice: a
line drawing of an empty lane for "That lane's empty", and of a recall rope for "Uh-oh, drop
the recall rope!". The not-found page offers a search, since meets are sometimes renamed;
an old meet address already redirects to its new one, so a 404 on a meet is rare. The error
page offers to try again, since most failures are brief.

Both offer a link to report the problem, which opens a new GitHub issue in this repository,
pre-filled with the page's path and the time. The website has no accounts, database or
mail of its own, and the repository is public and is where its problems are fixed, so a
report goes straight there with no form to run and nothing to store. The link carries only
the path, never the query, because the query can hold what the visitor searched for. A
visitor who prefers not to use GitHub loses nothing else.

Without JavaScript, the not-found page can come out blank. That is a bug in Next.js
([vercel/next.js#100596](https://github.com/vercel/next.js/issues/100596)), not in the site.

## Not built yet

These wait for the API to carry their data:

- the recently changed and coverage pages;
- a meet's history, its meet packages and event files, and its results;
- the clubs going, and the "club going" filter;
- the host linked to its club's website, and the pool's address and map
  ([#19](https://github.com/swimblocks/swim-meet-almanac/issues/19));
- the "Updated" badge for a meet whose meet package changed recently.
