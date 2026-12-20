// The almanac API's TypeScript client: the types generated from its OpenAPI document
// (schema.ts, by ../../generate.sh) and an openapi-fetch client that sends an OpenID Connect
// ID token, and optionally an end user, with every request.
import createClient, { type Client, type Middleware } from "openapi-fetch";
import type { components, paths } from "./schema.ts";

export type { components, paths };

type Schemas = components["schemas"];
export type Source = Schemas["swimblocks.almanac.v1.Source"];
export type Refresh = Schemas["swimblocks.almanac.v1.Refresh"];
export type Snapshot = Schemas["swimblocks.almanac.v1.Snapshot"];
export type Activity = Schemas["swimblocks.almanac.v1.Activity"];
export type ActivityData = Schemas["swimblocks.almanac.v1.ActivityData"];
export type Meet = Schemas["swimblocks.almanac.v1.Meet"];
export type Operation = Schemas["aep.api.Operation"];

// The header naming the end user a caller acts for.
export const END_USER_HEADER = "almanac-end-user";

// Where Cloud Run's own IAM check looks first. Given the token there, Cloud Run checks it and
// passes Authorization on intact, so the service can verify the token's signature itself;
// with Authorization alone, Cloud Run strips the signature.
export const SERVERLESS_AUTHORIZATION_HEADER = "X-Serverless-Authorization";

export interface AlmanacClientOptions {
  // Where the API is served, up to but not including `/v1/`, such as
  // `https://almanac.example.org`.
  baseUrl: string;
  // Returns a current ID token from one of the service's trusted issuers. Called before
  // each request; it should cache the token until it nears expiry.
  idToken: () => string | Promise<string>;
  // The end user the caller acts for, such as `anonymous`.
  endUser?: string;
  // The fetch to use; the global one by default.
  fetch?: typeof globalThis.fetch;
}

// Creates a client for the almanac API, such as
// `client.GET("/v1/meets", { params: { query: { filter } } })`.
export function createAlmanacClient(options: AlmanacClientOptions): Client<paths> {
  const client = createClient<paths>({ baseUrl: options.baseUrl, fetch: options.fetch });
  const auth: Middleware = {
    async onRequest({ request }) {
      const bearer = `Bearer ${await options.idToken()}`;
      request.headers.set("Authorization", bearer);
      request.headers.set(SERVERLESS_AUTHORIZATION_HEADER, bearer);
      if (options.endUser !== undefined) {
        request.headers.set(END_USER_HEADER, options.endUser);
      }
      return request;
    },
  };
  client.use(auth);
  return client;
}
