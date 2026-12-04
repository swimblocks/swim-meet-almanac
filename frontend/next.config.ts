import type { NextConfig } from "next";

const config: NextConfig = {
  // A self-contained server in .next/standalone, for the container image.
  output: "standalone",
  // The API client is TypeScript source, compiled with the site.
  transpilePackages: ["@swimblocks/almanac-api"],
  poweredByHeader: false,
};

export default config;
