"""Check whether swimming.ca's meet listing and meet pages are reachable from here.

GitHub-hosted runners are challenged by Cloudflare while Google Cloud is served.
`almanac-collector probe` fetches through the fetch service, as every fetch does, so it
checks that the service is served. It prints each fetch, status codes and the meet link
count, and exits 1 unless the listing returns 200 with at least one meet link and the first
meet page returns 200, or if a fetch fails.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from almanac_collector import fetch

LISTING_URL = "https://www.swimming.ca/events-results-hub/upcoming-meets/?province=63456&month="
MEET_LINK = re.compile(r"/swim-meet/\d+/?$")

Get = Callable[[str], tuple[int, bytes | str]]


@dataclass
class ProbeResult:
    listing_status: int
    meet_link_count: int = 0
    meet_url: str | None = None
    meet_status: int | None = None

    @property
    def ok(self) -> bool:
        return self.listing_status == 200 and self.meet_link_count >= 1 and self.meet_status == 200


def meet_links(html: bytes | str, base_url: str) -> list[str]:
    """Absolute URLs of the distinct `/swim-meet/<id>/` links in a page, in page order."""
    soup = BeautifulSoup(html, "lxml")
    urls = (urljoin(base_url, a["href"]) for a in soup.find_all("a", href=True))
    return list(dict.fromkeys(u for u in urls if MEET_LINK.search(u)))


def probe(get: Get, listing_url: str = LISTING_URL) -> ProbeResult:
    """Fetch the listing, then the first meet page it links to. `get` returns (status, body)."""
    status, html = get(listing_url)
    result = ProbeResult(listing_status=status)
    if status != 200:
        return result
    links = meet_links(html, listing_url)
    result.meet_link_count = len(links)
    if links:
        result.meet_url = links[0]
        result.meet_status, _ = get(links[0])
    return result


def service_get(client: fetch.Client) -> Get:
    """A `get` that fetches through the fetch service, always asking the site, and prints
    each fetch."""

    def get(url: str) -> tuple[int, bytes]:
        page = client.get(url)
        print(f"fetched:    {page.status_code}  {page.cache_status}  {page.revision}  {url}")
        return page.status_code, page.content

    return get


def run(get: Get | None = None) -> int:
    """Run the probe, print the result, and return the process exit code."""
    try:
        result = probe(get or service_get(fetch.from_environment()))
    except fetch.FetchError as error:
        print(f"FAILED: {error}")
        return 1
    print(f"listing:    {result.listing_status}  {LISTING_URL}")
    print(f"meet links: {result.meet_link_count}")
    if result.meet_url:
        print(f"meet page:  {result.meet_status}  {result.meet_url}")
    print("OK: swimming.ca is reachable" if result.ok else "BLOCKED or broken: see above")
    return 0 if result.ok else 1
