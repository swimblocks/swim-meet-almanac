# frontend

The almanac's website: Next.js (App Router), rendered on request from the almanac API through
the generated TypeScript client in [`api/typescript`](../api/typescript), built to the
[prototypes](../prototypes/README.md). [Frontend](../docs/design/0001-initial-design.md#frontend)
in 0001 describes it.

| Page | Route | Prototype |
|---|---|---|
| Weekend list, the main page | `/` (`?season=2026`, `?past=1`, `?q=`, `?course=`, `?status=`, `?province=`, `?scope=`; a meet's badges turn their filter on and off) | [`weekends.html`](../prototypes/weekends.html) |
| Meet page | `/meets/<slug>`; an old slug redirects to the current one | [`meet.html`](../prototypes/meet.html), [`meet-shell.html`](../prototypes/meet-shell.html) for a meet out of province |

Not yet built: the recently changed and coverage pages, a meet's history and meet packages,
the clubs going and the "club going" filter, the host linked to its club's website, and the
"Updated" badge. They wait for the API to carry that data.

## Developing

```bash
npm ci
npm run dev        # needs the variables below
npm run lint
npm run typecheck
npm test           # vitest: the data shaping, and the pages rendered against a fake API
npm run build
```

`npm ci` copies `api/typescript` into `node_modules` (`install-links` in `.npmrc`); run it
again after changing the client.

## Configuration

| Variable | What it is |
|---|---|
| `ALMANAC_API_URL` | The API's HTTP/JSON address, up to but not including `/v1/`, such as `https://almanac.example.org` |
| `ALMANAC_API_AUDIENCE` | The audience of the ID token the API expects; `ALMANAC_API_URL` when not set |
| `ALMANAC_ID_TOKEN` | An OpenID Connect ID token to send as it is, from any issuer the API trusts. When not set, the site asks the Google metadata server for one, as on Cloud Run |
| `ALMANAC_ORIGIN_SECRET` | The value Cloudflare puts in the `x-almanac-origin` header of every request it forwards. When set, the site answers any request without it with 403, so only Cloudflare can reach it. Leave it unset locally |
| `PORT` | The port to serve on; 8080 in the image |

Every call sends the site's ID token and `almanac-end-user: anonymous`: the site reads on
behalf of its visitors, as the anonymous user. Logs are JSON lines on standard output, one
`api_call` per API call with its path, status and duration; never a visitor's search.

## Image

```bash
docker build -f frontend/Dockerfile -t almanac-frontend .   # from the repository's root
```

Next.js's standalone server on distroless Node, serving on port 8080. The release workflow
publishes it to `FRONTEND_IMAGE` ([the release workflow](../docs/reference/release-workflow.md)).

## Deploying

Outside this repo, the deployment needs:

- **A service running the image**, such as a Cloud Run service, with the variables above. It
  must allow unauthenticated requests (visitors reach it through Cloudflare), or sit behind a
  load balancer that does.
- **The site's identity**: the service's service account. The API must trust its tokens'
  issuer, accept the audience, and grant it `GetMeet` and `ListMeets` (and later the other
  read methods) on behalf of `anonymous`.
- **Cloudflare in front**: a proxied DNS record for the site's hostname pointing at the
  service, a rule (or Worker) that rewrites the `Host` header to the service's own hostname,
  since a Cloud Run `run.app` hostname won't accept another, and a rule that sets
  `x-almanac-origin` to the same secret as `ALMANAC_ORIGIN_SECRET`. TLS "Full (strict)". The
  pages send no `Cache-Control`, so Cloudflare doesn't cache them by default; a cache rule
  for `/` and `/meets/*` with a short edge TTL (a few minutes) takes load off the API, since
  the data changes at most hourly.
- **A release** publishes a new image; deploying it to the service is the deployment's step.
