"use client";
// A link to report a problem as a GitHub issue, pre-filled with the page's path and the time.
// Only the path: never the query, which can hold what a visitor searched for.

const NEW_ISSUE = "https://github.com/swimblocks/swim-meet-almanac/issues/new";

export function issueUrl(title: string, path?: string, time?: string): string {
  const lines = [
    "What were you looking for, and how did you get here?",
    "",
    "",
    "---",
    ...(path ? [`Page: \`${path}\``] : []),
    ...(time ? [`Time: ${time}`] : []),
  ];
  const query = new URLSearchParams({ title, body: lines.join("\n") });
  return `${NEW_ISSUE}?${query}`;
}

export function FeedbackLink({ title, children }: { title: string; children: React.ReactNode }) {
  // The path and time are added as the visitor reaches for the link: by pointer or keyboard.
  const fill = (event: React.SyntheticEvent<HTMLAnchorElement>) => {
    event.currentTarget.href = issueUrl(title, window.location.pathname, new Date().toISOString());
  };
  return (
    <a href={issueUrl(title)} rel="external" onPointerDown={fill} onFocus={fill}>
      {children}
    </a>
  );
}
