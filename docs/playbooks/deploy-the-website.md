# Deploy the website

Once, for whoever runs the almanac: run the website's image as a service behind Cloudflare.
Its settings and the access it needs are in the [reference](../reference/frontend.md).

## Run the image

A release publishes the image only when the repository secret `FRONTEND_IMAGE` names where
it goes; set it first ([the release workflow](../reference/release-workflow.md)). The image
serves on port 8080. Run it as a service,
such as a Cloud Run service, with `ALMANAC_API_URL`, `ALMANAC_ORIGIN_SECRET` (a long random
value, kept as a secret; Cloudflare sends the same one) and, if the API's audience isn't its
URL, `ALMANAC_API_AUDIENCE`. It must allow unauthenticated requests, since visitors reach it
through Cloudflare, or sit behind a load balancer that does.

Deploying a new image to the service, after a release, is the deployment's step, not the
release workflow's.

## Give it an identity

The service's identity, such as its service account, is the site's. The API must trust its
tokens' issuer, accept its audience, and grant it `GetMeet` and `ListMeets` (and later the
other read methods) on behalf of `anonymous`.

## Put Cloudflare in front

- Add a proxied DNS record for the site's hostname pointing at the service. A Cloud Run
  service's own `run.app` hostname won't accept another `Host`, so add an Origin Rule (or a
  Worker) that rewrites the `Host` header to it; no domain mapping is needed.
- Add a Transform Rule that sets the request header `x-almanac-origin` to the value of
  `ALMANAC_ORIGIN_SECRET`. Without it, the site answers every request with 403.
- Set TLS to "Full (strict)".
- Optionally, cache pages at the edge to take load off the API. The pages are rendered on
  request and send `Cache-Control: private, no-cache, no-store`, so Cloudflare caches nothing
  unless a cache rule overrides that. Such a rule should match only `/` and `/meets/*`, skip
  requests with an `RSC` header (Next.js's in-page navigation, which must not get cached
  HTML), keep the whole query string in the cache key, ignore the origin's `Cache-Control`
  with an edge TTL of a few minutes, and cache only successful responses. The data changes
  at most hourly, so a few minutes shows no meet stale for long.

## Check it

Open the site: the weekend list shows this weekend. Each page load logs one `api_call` per
API call; a status of 401 or 403 there means the identity or its grant is wrong. A page
that is only `Forbidden`, with no `api_call` logged, means the `x-almanac-origin` header is
missing or wrong.
