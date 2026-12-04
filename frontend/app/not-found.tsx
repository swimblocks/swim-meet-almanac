import Link from "next/link";
import { SiteHeader } from "@/components/site_header.tsx";

export default function NotFound() {
  return (
    <>
      <SiteHeader />
      <main>
        <h1>Not found</h1>
        <p>
          We don&apos;t know that page. <Link href="/">See the meets by weekend.</Link>
        </p>
      </main>
    </>
  );
}
