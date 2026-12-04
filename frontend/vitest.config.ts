import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

const here = (path: string) => fileURLToPath(new URL(path, import.meta.url));

export default defineConfig({
  resolve: {
    alias: {
      "@": here("."),
      // Next.js resolves it for server code; the tests run on the server's side too.
      "server-only": here("tests/server_only.ts"),
    },
  },
  test: { include: ["tests/**/*.test.{ts,tsx}"], environment: "node" },
});
