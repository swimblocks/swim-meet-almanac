// Runs before every page: refuses requests that didn't come through Cloudflare (lib/origin.ts).
import { NextResponse, type NextRequest } from "next/server";
import { ORIGIN_HEADER, ORIGIN_SECRET_ENV, originAllowed } from "@/lib/origin.ts";

export function proxy(request: NextRequest) {
  if (originAllowed(request.headers.get(ORIGIN_HEADER), process.env[ORIGIN_SECRET_ENV])) {
    return NextResponse.next();
  }
  return new NextResponse("Forbidden\n", {
    status: 403,
    headers: { "content-type": "text/plain; charset=utf-8" },
  });
}
