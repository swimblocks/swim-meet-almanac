import { afterEach, describe, expect, it, vi } from "vitest";
import { expiry, loggingFetch, metadataIdToken } from "@/lib/api.ts";

const jwt = (exp: number) =>
  `h.${Buffer.from(JSON.stringify({ exp })).toString("base64url")}.s`;

afterEach(() => vi.restoreAllMocks());

describe("ID tokens", () => {
  it("reads a token's expiry", () => {
    expect(expiry(jwt(2_000_000_000))).toBe(2_000_000_000_000);
  });

  it("asks the metadata server once while the token lasts", async () => {
    const token = jwt(Math.floor(Date.now() / 1000) + 3600);
    const fetch = vi.fn(async () => new Response(token));
    const idToken = metadataIdToken("https://almanac.test", fetch);
    expect(await idToken()).toBe(token);
    expect(await idToken()).toBe(token);
    expect(fetch).toHaveBeenCalledTimes(1);
    const [url, init] = fetch.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toContain("audience=https%3A%2F%2Falmanac.test");
    expect(init.headers).toEqual({ "Metadata-Flavor": "Google" });
  });
});

describe("API call logs", () => {
  it("log the path and status, not the query", async () => {
    const lines: string[] = [];
    vi.spyOn(console, "log").mockImplementation((line: string) => lines.push(line));
    const fetch = loggingFetch(async () => new Response("{}", { status: 200 }));
    await fetch("https://almanac.test/v1/meets?filter=secret");
    const line = JSON.parse(lines[0]);
    expect(line).toMatchObject({ event: "api_call", path: "/v1/meets", status: 200 });
    expect(lines[0]).not.toContain("secret");
  });
});
