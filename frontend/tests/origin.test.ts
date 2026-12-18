import { describe, expect, it } from "vitest";
import { originAllowed } from "@/lib/origin.ts";

describe("the origin check", () => {
  it("lets every request through when no secret is set", () => {
    expect(originAllowed(null, undefined)).toBe(true);
    expect(originAllowed(null, "")).toBe(true);
  });

  it("needs the header to match the secret exactly", () => {
    expect(originAllowed("s3cret", "s3cret")).toBe(true);
    expect(originAllowed(null, "s3cret")).toBe(false);
    expect(originAllowed("", "s3cret")).toBe(false);
    expect(originAllowed("s3cre", "s3cret")).toBe(false);
    expect(originAllowed("s3cret!", "s3cret")).toBe(false);
    expect(originAllowed("S3CRET", "s3cret")).toBe(false);
  });
});
