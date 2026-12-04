// The almanac API, called as this website on behalf of the anonymous user.
//
// - ALMANAC_API_URL: where the API is served, such as https://almanac.example.org.
// - ALMANAC_API_AUDIENCE: the audience of the ID token the API expects; the URL when unset.
// - ALMANAC_ID_TOKEN: an OpenID Connect ID token to send as it is, from any issuer the API
//   trusts. When unset, the token comes from the Google metadata server, as on Cloud Run.
import "server-only";

import { createAlmanacClient } from "@swimblocks/almanac-api";
import { log } from "./log.ts";

export const ANONYMOUS = "anonymous";
const METADATA_IDENTITY =
  "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/identity";

export class ConfigError extends Error {}

type Fetch = typeof globalThis.fetch;

// ID tokens from the Google metadata server, kept until five minutes before they expire.
export function metadataIdToken(audience: string, fetch: Fetch = globalThis.fetch) {
  let cached: { token: string; expires: number } | undefined;
  return async (): Promise<string> => {
    if (cached && cached.expires - Date.now() > 5 * 60_000) return cached.token;
    const url = `${METADATA_IDENTITY}?audience=${encodeURIComponent(audience)}`;
    const response = await fetch(url, { headers: { "Metadata-Flavor": "Google" } });
    if (!response.ok) throw new Error(`metadata server answered ${response.status}`);
    const token = (await response.text()).trim();
    cached = { token, expires: expiry(token) };
    return token;
  };
}

// When a JWT expires, in milliseconds; now when it can't be read.
export function expiry(token: string): number {
  try {
    const payload = JSON.parse(Buffer.from(token.split(".")[1], "base64url").toString());
    return typeof payload.exp === "number" ? payload.exp * 1000 : Date.now();
  } catch {
    return Date.now();
  }
}

// A fetch that logs each API call: method, path, status and duration, never the query,
// which can hold what a visitor searched for.
export function loggingFetch(fetch: Fetch = globalThis.fetch): Fetch {
  return async (input, init) => {
    const request = new Request(input, init);
    const started = performance.now();
    let status = 0;
    try {
      const response = await fetch(request);
      status = response.status;
      return response;
    } finally {
      log("api_call", {
        severity: status === 0 || status >= 500 ? "ERROR" : "INFO",
        method: request.method,
        path: new URL(request.url).pathname,
        status,
        duration_ms: Math.round(performance.now() - started),
      });
    }
  };
}

export type AlmanacClient = ReturnType<typeof createAlmanacClient>;

let client: AlmanacClient | undefined;

export function almanac(env: NodeJS.ProcessEnv = process.env): AlmanacClient {
  if (client) return client;
  const baseUrl = env.ALMANAC_API_URL;
  if (!baseUrl) throw new ConfigError("ALMANAC_API_URL is not set");
  const token = env.ALMANAC_ID_TOKEN;
  client = createAlmanacClient({
    baseUrl,
    idToken: token ? () => token : metadataIdToken(env.ALMANAC_API_AUDIENCE || baseUrl),
    endUser: ANONYMOUS,
    fetch: loggingFetch(),
  });
  return client;
}
