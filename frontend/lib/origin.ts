// Only Cloudflare may reach the site: it adds a secret header to every request it forwards,
// and the site refuses requests without it, so its own run.app address answers no one else.
import { timingSafeEqual } from "node:crypto";

// The header Cloudflare sets, and the variable holding the value it must have.
export const ORIGIN_HEADER = "x-almanac-origin";
export const ORIGIN_SECRET_ENV = "ALMANAC_ORIGIN_SECRET";

// Whether a request with this header value may be served. With no secret configured, as when
// running locally, every request may.
export function originAllowed(header: string | null, secret: string | undefined): boolean {
  if (!secret) return true;
  if (header === null) return false;
  const given = Buffer.from(header);
  const wanted = Buffer.from(secret);
  return given.length === wanted.length && timingSafeEqual(given, wanted);
}
