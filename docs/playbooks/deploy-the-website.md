# Deploy the website

Once, for whoever runs the almanac: run the website's image as a service behind Cloudflare.
Its settings and the access it needs are in the [reference](../reference/frontend.md).

## Run the image

Each release publishes the image to `FRONTEND_IMAGE` ([the release
workflow](../reference/release-workflow.md)); it serves on port 8080. Run it as a service,
such as a Cloud Run service, with `ALMANAC_API_URL` and, if the API's audience isn't its URL,
`ALMANAC_API_AUDIENCE`. It must allow unauthenticated requests, since visitors reach it
through Cloudflare, or sit behind a load balancer that does.

Deploying a new image to the service, after a release, is the deployment's step, not the
release workflow's.

## Give it an identity

The service's identity, such as its service account, is the site's. The API must trust its
tokens' issuer, accept its audience, and grant it `GetMeet` and `ListMeets` (and later the
other read methods) on behalf of `anonymous`.

## Put Cloudflare in front

- Add a proxied DNS record for the site's hostname pointing at the service. On Cloud Run,
  that takes a domain mapping or a load balancer with a serverless NEG: the service's own
  `run.app` hostname won't accept another `Host`.
- Set TLS to "Full (strict)".
- Add a cache rule for `/` and `/meets/*` with a short edge TTL, a few minutes. The pages
  send no `Cache-Control`, so Cloudflare doesn't cache them by default, and the data changes
  at most hourly, so a few minutes takes load off the API without showing stale meets for
  long.
- Optionally, accept only Cloudflare's addresses at the service, or use an authenticated
  origin pull.

## Check it

Open the site: the weekend list shows this weekend. Each page load logs one `api_call` per
API call; a status of 401 or 403 there means the identity or its grant is wrong.
