# Website reference

The website's routes, settings, error pages, logs and access, as built. Why it works this
way is in the [explanation](../explanation/frontend.md); what each page should show is in the
[prototypes](../../prototypes/README.md).

## Routes

| Route | Page | Prototype |
|---|---|---|
| `/` | The weekend list, the main page: a season's meets by weekend, empty weekends included | [`weekends.html`](../../prototypes/weekends.html) |
| `/meets/<slug>` | A meet's page. An old slug redirects permanently (308) to the current one; an unknown slug is the not-found page | [`meet.html`](../../prototypes/meet.html); [`meet-shell.html`](../../prototypes/meet-shell.html) for a meet out of province or out of country |

Every page is rendered on request (`dynamic = "force-dynamic"`). The navigation has one
entry, **Meets**, the weekend list.

### The weekend list's parameters

| Parameter | What it does |
|---|---|
| `season` | The season, by the year it starts: `2026` is Sep 1, 2026 to Aug 31, 2027. A year outside 2000 to 2100, or anything else, means the current season |
| `past=1` | Shows the current season's weekends before this one. Other seasons always show every weekend |
| `q` | Search text, up to 100 characters, matched in a meet's name, host, pool and location, ignoring case |
| `course` | `SCM`, `LCM` or `SCY` |
| `status` | `PLANNED`, `LISTED`, `SANCTIONED`, `COMPLETED` or `CANCELLED` |
| `province` | `CA-ON` |
| `scope` | `IN_PROVINCE`, `OUT_OF_PROVINCE` or `OUT_OF_COUNTRY`, shown as **Where** |

A value the page doesn't offer is ignored. A meet's status and scope badges link to the list
with that filter turned on, or off when it already is.

Meets with no start date belong to no season: the current season's list shows them under
**Dates not known yet**. A meet that lasts past its first weekend is listed again under each
later weekend it is still on.

### The meet page

Shows the meet's name, badges, dates, host ("Not known yet" when there is none), pool and
course, location and last change. A meet with a swimming.ca meet ID gets an **Official page
on swimming.ca** link. A meet out of province or out of country gets the bare-bones page,
which says everything on it comes from clubs' schedules and has no meet package section.

## Error pages

| Page | When | What it offers |
|---|---|---|
| Not found, "That lane's empty" | An unknown route or meet. Status 404 | A search box, a link to this weekend's meets, and a link to report it |
| Error, "Uh-oh, drop the recall rope!" | A page failed to render, such as when the API didn't answer. Status 500 | **Try again**, which fetches the page from the server again, and a link to report it |

Each report link opens a new GitHub issue in this repository, titled "Page not found" or
"Page failed to load", pre-filled with the page's path and the time. Never the query, which
can hold what a visitor searched for.

## Settings

| Variable | What it is |
|---|---|
| `ALMANAC_API_URL` | Required. The API's HTTP/JSON address, up to but not including `/v1/`, such as `https://almanac.example.org`. Without it, every page that reads the API is the error page |
| `ALMANAC_API_AUDIENCE` | The audience of the ID token the API expects; `ALMANAC_API_URL` when not set |
| `ALMANAC_ID_TOKEN` | An OpenID Connect ID token to send as it is, from any issuer the API trusts. When not set, the site asks the Google metadata server for one for the audience, as on Cloud Run, and keeps it until five minutes before it expires |
| `ALMANAC_ORIGIN_SECRET` | The value Cloudflare puts in the `x-almanac-origin` header of every request it forwards. When set, any request without that exact value gets a plain `403 Forbidden`, before any page runs. Unset, as locally, every request is served |
| `PORT` | The port to serve on; 8080 in the image |
| `ALMANAC_FRONTEND_REVISION` | The commit the image was built from, set in the image from its `REVISION` build argument. Nothing reads it yet |

## API calls

Every call sends the site's ID token and `almanac-end-user: anonymous`.

| Page | Calls |
|---|---|
| Weekend list | `ListMeets` for the season's dated meets, pages of 1,000 until the last; in the current season, a second `ListMeets` for the meets with no start date |
| Meet page | One `ListMeets` with `slug == "<slug>" \|\| "<slug>" in previous_slugs`, shared by the page and its metadata |

Search text is quoted as a CEL string and every other choice is checked against the values
the page offers, so nothing a visitor types becomes part of a filter's expression.

## Logs

JSON, one object per line on standard output, each with `severity`, `event` and `time`:

| Event | When, and its fields |
|---|---|
| `api_call` | One per API call: `method`, `path`, `status` (0 when there was no answer), `duration_ms`. `ERROR` for no answer or a 5xx. Never the query |

## Access

The site's identity needs the API to trust its tokens' issuer and audience, and to grant it
`GetMeet` and `ListMeets` on behalf of `anonymous`. Deploying it: the
[playbook](../playbooks/deploy-the-website.md).

## Commands

From `frontend/`:

| Command | What it does |
|---|---|
| `npm ci` | Installs the dependencies, copying `api/typescript` into `node_modules`. Run it again after changing the client |
| `npm run dev` | Serves the site on port 3000, rebuilding on change. Needs the settings above |
| `npm run stub-api` | Serves a stub API with fictional meets on port 4010 (`PORT` to change it) ([how](../how-to/contributor/run-the-website-against-a-stub-api.md)) |
| `npm run lint`, `npm run typecheck` | ESLint, and TypeScript's check |
| `npm test` | vitest: the data shaping, and the pages rendered against a fake API (`tests/fake_api.ts`) |
| `npm run build`, `npm start` | The production build, and serving it |

[`frontend.yml`](../../.github/workflows/frontend.yml) runs lint, typecheck, tests and the
build on every change under `frontend/`.
