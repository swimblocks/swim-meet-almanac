# Tutorial: run the website and add a meet to it

In this tutorial you run the website on your own machine against a stub API, watch the
calls it makes, add a meet of your own and rename it. On the way you meet the API's Meets,
their filters and their slugs. You need a checkout of this repository and Node 24. You don't
need the almanac service or any cloud access. It takes about twenty minutes.

Nothing you change here is meant to be committed: it is practice.

## 1. Start the stub API

The real website reads the almanac API. Here a stub stands in for it: a small server with a
dozen fictional meets, placed around today. From the repository's root:

```bash
cd frontend
npm ci
npm run stub-api
```

It prints `Stub almanac API on http://127.0.0.1:4010`. Leave it running.

## 2. Start the website

In a second terminal, in `frontend/`:

```bash
ALMANAC_API_URL=http://127.0.0.1:4010 ALMANAC_ID_TOKEN=stub npm run dev
```

`ALMANAC_API_URL` says where the API is. Every call to the API carries an ID token; the stub
doesn't check it, so any text will do.

Open <http://localhost:3000>. You see this season's weekends, starting with this one, with
the stub's meets in them and "No meets known" on the empty weekends. At the end, under
**Dates not known yet**, is the Summer Time Trial, which has no dates.

## 3. Watch the API calls

Look at the stub's terminal. Loading the page made two calls:

```text
GET /v1/meets start_date >= "2026-09-01" && start_date <= "2027-08-31"
GET /v1/meets !(start_date >= "0001-01-01")
```

Both are ListMeets, and the text after the path is its `filter`, in the subset of CEL the
API accepts. The first asks for the season's meets. The second asks for meets with no start
date: such a meet matches no comparison, so only they pass `!(…)`. Your dates are this
season's. The stub's meets are placed around today, so near the start of September some of
them fall in the season next door: use the season bar's arrows to find them.

Now type `lake` in the search box and press Enter. The page reloads with one meet, and the
stub shows a filter with `name.contains("lake") || host_name.contains("lake") || …`. The API
does the searching; the website only writes the filter.

Clear the search, then click an **Out of province** badge. The list shows only that meet,
with `scope == "OUT_OF_PROVINCE"` in the filter. Click the badge again to turn it off.

## 4. Open a meet

Click **Lakeview Winter Invitational**. Its address is `/meets/<date>-lakeview-winter-invitational`:
the part after `/meets/` is the Meet's **slug**, its start date and name. The stub shows the
call that found it:

```text
GET /v1/meets slug == "…-lakeview-winter-invitational" || "…-lakeview-winter-invitational" in previous_slugs
```

The page has an **Official page on swimming.ca** link, because the meet has a swimming.ca
meet ID among its `identifiers`. Open **Coupe des Glaciers** too: it is out of province, so
it gets the bare-bones page, with no meet package section.

## 5. Add a meet

Open `frontend/scripts/stub_api.mjs` and find `MEETS`. Add a meet two weekends from now,
after the Harbourfront Classic:

```js
  meet(saturday(2), 2, "Tutorial Invitational", {
    host_name: "Imaginary Swim Club",
    pool: "Imaginary Pool",
    location: "Nowhere, ON",
    course: "LCM",
    state: "LISTED",
  }),
```

`saturday(2)` is two weekends from now and `2` is its length in days. Stop the stub with
Ctrl+C, start it again with `npm run stub-api`, and reload the website. Your meet is in that
weekend, with a **Listed** badge. Click it: its page shows the host, pool and course you
gave it.

Now remove its `host_name` line, restart the stub and reload the meet's page. The host is
"Not known yet". The website shows only what the API has, and says so when it has nothing.

## 6. Rename it

A meet's name changes now and then, and so does its slug, but links to the old one in
clubs' emails must keep working. The API keeps a Meet's earlier slugs in `previous_slugs`.

Copy your meet's address from the browser. In the stub, rename the meet to
"Tutorial Classic", and give it its old slug, the part after `/meets/`:

```js
  meet(saturday(2), 2, "Tutorial Classic", {
    previous_slugs: ["<the old slug>"],
    // …
  }),
```

Restart the stub and open the old address. The website finds the Meet by its old slug and
redirects you to its new address.

## 7. See an error page

Stop the stub and reload the page. The API doesn't answer, so you get "Uh-oh, drop the
recall rope!", with **Try again**. Start the stub again and press **Try again**: the page
comes back. Now open <http://localhost:3000/meets/no-such-meet>: "That lane's empty".

Stop both programs, and undo your changes to the stub with `git checkout scripts/stub_api.mjs`.

## What you've learned

- The website renders every page on the server from the API, and has no data of its own.
- It reads Meets with ListMeets and a CEL filter: by season, by search, by badge and by slug.
- A Meet's slug can change; its old slugs keep leading to it.

Next: [How the almanac works](../explanation/how-the-almanac-works.md) explains where Meets
come from, and [How the website works](../explanation/frontend.md) why it is built this way.
To read sites into the almanac, [write your first connector](write-a-connector.md).
