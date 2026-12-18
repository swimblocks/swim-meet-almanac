import Link from "next/link";
import type { Badge } from "@/lib/meets.ts";

// A meet's badges. Given `link`, a badge that stands for a filter links to the list with that
// filter turned on, or off when `on` says it already is.
export function Badges({
  badges,
  link,
}: {
  badges: Badge[];
  link?: (badge: Badge) => { href: string; on: boolean } | undefined;
}) {
  return (
    <>
      {badges.map((badge) => {
        const target = link?.(badge);
        const className = `badge ${badge.tone}`;
        if (!target) {
          return (
            <span key={badge.label} className={className}>
              {badge.label}
            </span>
          );
        }
        return (
          <Link
            key={badge.label}
            href={target.href}
            className={target.on ? `${className} on` : className}
            aria-current={target.on ? "true" : undefined}
            title={target.on ? `Show all, not only ${badge.label}` : `Show only ${badge.label}`}
          >
            {badge.label}
          </Link>
        );
      })}
    </>
  );
}
