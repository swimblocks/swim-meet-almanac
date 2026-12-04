import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "Swim Meet Almanac", template: "%s — Swim Meet Almanac" },
  description: "Canadian swim meets, past and upcoming, by weekend.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
