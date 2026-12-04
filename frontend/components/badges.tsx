import type { Badge } from "@/lib/meets.ts";

export function Badges({ badges }: { badges: Badge[] }) {
  return (
    <>
      {badges.map((badge) => (
        <span key={badge.label} className={`badge ${badge.tone}`}>
          {badge.label}
        </span>
      ))}
    </>
  );
}
