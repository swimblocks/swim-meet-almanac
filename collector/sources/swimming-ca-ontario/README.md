# swimming-ca-ontario

swimming.ca's upcoming-meet listing for Swim Ontario, read by the
[`swimming-ca` connector](../../connectors/swimming-ca/README.md) once a day.

- **What it gives:** every meet swimming.ca lists for Ontario in the coming months, Swimming
  Canada's meets held in Ontario included, with dates, name, host club and course, keyed by
  the swimming.ca meet ID.
- **What it doesn't:** meet pages, meet packages and event files. swimming.ca's robots.txt
  disallows `/swim-meet/`, and the meet pages sit behind a challenge; the packages are on
  SportLoMo, whose robots.txt disallows everything. Both are watched
  (`watchedUrlPatterns`) for when that changes.
- **Odd things about the site:** the listing with no month chosen is labelled "Next 30
  Days" but shows every month up to about eight ahead; the connector fetches any later month
  the month selector offers. Meets drop off the listing once they start, so a meet that has
  happened is no longer in this Source's Snapshots.
