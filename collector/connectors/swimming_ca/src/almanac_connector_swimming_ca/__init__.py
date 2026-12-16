"""The swimming.ca connector: reads swimming.ca's upcoming-meet listing for one province.

v1 reads the listing only, never meet pages (docs/design/0001-initial-design.md, "1.
swimming.ca listings"): swimming.ca's robots.txt disallows `/swim-meet/`, and the pages sit
behind a challenge. Each listing row gives a meet's dates, name, governing body, host club,
course, meet type, status and entry deadline, and links its meet page, whose number is the
meet's stable ID.

The listing with no month chosen shows the coming months, each under its own heading. The
month selector offers the months the site knows; any month it offers that the first page has
no heading for is fetched on its own, so nothing past the first page's range is missed.
"""

from __future__ import annotations

import re
from datetime import date
from typing import ClassVar
from urllib.parse import urlencode

from bs4 import BeautifulSoup, Tag
from google.type import date_pb2
from swimblocks.almanac.v1 import activity_pb2, source_pb2

from almanac_collector.connector import Fetcher, Page, ParseError, Snapshot

__all__ = ["LISTING_URL", "SwimmingCa", "listing_url", "parse_listing"]

LISTING_URL = "https://www.swimming.ca/events-results-hub/upcoming-meets/"
MEET_URL = re.compile(r"/swim-meet/(\d+)/?$")
MEET_SYSTEM = "https://almanac.swimblocks.org/identifiers/swimming-ca-meet"
COLUMNS = ["Date", "Meet Name", "Province", "Club", "Course", "Meet Type", "Status"]
NO_MEETS = "No Meets Found"

MONTHS = {
    name: number
    for number, name in enumerate(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1
    )
}
HEADING = re.compile(r"^([A-Z][a-z]{2}) (\d{4})$")
DATES = re.compile(r"^([A-Z][a-z]{2}) (\d{1,2})(?:\s*-\s*(?:([A-Z][a-z]{2}) )?(\d{1,2}))?$")
COURSES = {
    "Short Course Meters": activity_pb2.SCM,
    "Long Course Meters": activity_pb2.LCM,
    "Short Course Yards": activity_pb2.SCY,
}

Kind = activity_pb2.ActivityData.Kind
ReportedState = activity_pb2.ActivityData.ReportedState
# The listing's statuses. Any other is kept as text only, with the state unset.
STATES = {
    "Awaiting Approval": ReportedState.AWAITING_APPROVAL,
    "Listed": ReportedState.LISTED,
    "Active": ReportedState.ACTIVE,
    "Cancelled": ReportedState.CANCELLED,
}


def listing_url(province: str, month: str = "") -> str:
    """Builds the URL of a province's listing.

    Args:
        province: swimming.ca's ID for the province's listing, such as `63456` for Ontario.
        month: The month to list, `YYYY-MM-01`; empty for the coming months.

    Returns:
        The listing's URL.
    """
    return f"{LISTING_URL}?{urlencode({'province': province, 'month': month})}"


class SwimmingCa:
    """Reads a province's listing of upcoming meets on swimming.ca.

    The Source's connector options are `province`, swimming.ca's ID for the province's
    listing (Ontario is `63456`), and `provinceCode`, its ISO 3166-2 code, such as `CA-ON`,
    given to every Activity.
    """

    name: ClassVar[str] = "swimming-ca"

    def collect(self, source: source_pb2.Source, fetch: Fetcher, today: date) -> Snapshot:
        """Reads the listing, then each month its month selector offers that the first page
        shows no heading for; see `Connector.collect`.

        Raises:
            FetchFailed: A listing page could not be fetched.
            ParseError: The options name no province, a page isn't a listing or has no
                month selector, or a row can't be read.
        """
        options = source.connector_options
        province = str(options["province"]) if "province" in options else ""
        if not province:
            raise ParseError("the Source's connectorOptions name no province")
        province_code = str(options["provinceCode"]) if "provinceCode" in options else ""

        first = fetch.get(listing_url(province))
        listing = _read(first, province_code)
        if not listing.months:
            # Without it the months past the first page's are unknown, and a partial
            # Snapshot would mark their meets gone.
            raise ParseError("no month selector on the listing")
        pages, activities = [first], {}
        _add(activities, listing.activities)
        for month in listing.months:
            if month[:7] in listing.headings:
                continue
            page = fetch.get(listing_url(province, month))
            pages.append(page)
            _add(activities, _read(page, province_code).activities)
        return Snapshot(activities=list(activities.values()), pages=pages)


def _read(page: Page, province_code: str) -> Listing:
    if page.status_code != 200:
        raise ParseError(f"{page.uri} answered {page.status_code}")
    listing = parse_listing(page.content, province_code)
    for activity in listing.activities:
        activity.page_uri = page.final_uri or page.uri
        activity.page_revision = page.revision
    return listing


def _add(activities: dict, found: list[activity_pb2.ActivityData]) -> None:
    for activity in found:
        activities.setdefault(activity.key, activity)


class Listing:
    """What one listing page shows.

    Attributes:
        activities: The meets, in the page's order.
        months: The month selector's values, `YYYY-MM-01`.
        headings: The months the page shows, `YYYY-MM`.
    """

    def __init__(self) -> None:
        self.activities: list[activity_pb2.ActivityData] = []
        self.months: list[str] = []
        self.headings: set[str] = set()


def parse_listing(html: bytes | str, province_code: str = "") -> Listing:
    """Reads one listing page.

    Args:
        html: The page.
        province_code: The ISO 3166-2 code given to every Activity, such as `CA-ON`.

    Returns:
        The page's meets, month selector and month headings.

    Raises:
        ParseError: The page isn't a listing, a heading or row can't be read, or it has no
            meets without saying so.
    """
    soup = BeautifulSoup(html, "lxml")
    table = _listing_table(soup)
    listing = Listing()
    select = soup.find("select", attrs={"name": "month"})
    if select is not None:
        listing.months = [o["value"] for o in select.find_all("option") if o.get("value")]

    year = month = None
    no_meets = False
    for row in table.select("tbody > tr"):
        if "row-heading" in (row.get("class") or []):
            text = row.get_text(" ", strip=True)
            if match := HEADING.match(text):
                if match[1] not in MONTHS:
                    raise ParseError(f"unexpected heading {text!r}")
                month, year = MONTHS[match[1]], int(match[2])
                listing.headings.add(f"{year:04d}-{month:02d}")
            elif text == NO_MEETS:
                no_meets = True
            else:
                raise ParseError(f"unexpected heading {text!r}")
            continue
        if year is None:
            raise ParseError("a meet row before any month heading")
        listing.activities.append(_activity(row, year, month, province_code))
    if not listing.activities and not no_meets:
        # An empty table without the site's own marker is more likely a cut-off page or a
        # new layout than a month with no meets, and a Snapshot from it would mark every
        # meet gone.
        raise ParseError(f"no meets and no {NO_MEETS!r} on the listing")
    return listing


def _listing_table(soup: BeautifulSoup) -> Tag:
    for table in soup.find_all("table"):
        header = [th.get_text(" ", strip=True) for th in table.select("thead th")]
        if header[: len(COLUMNS)] == COLUMNS:
            return table
    raise ParseError("no meet listing table on the page")


def _activity(row: Tag, year: int, month: int, province_code: str) -> activity_pb2.ActivityData:
    cells = row.find_all("td", recursive=False)
    if len(cells) < len(COLUMNS):
        raise ParseError(f"a meet row with {len(cells)} cells")
    dates, name, _governing_body, club, course, meet_type, state, *_ = (
        cell.get_text(" ", strip=True) for cell in cells
    )
    link = cells[1].find("a", href=True)
    meet = MEET_URL.search(link["href"]) if link else None
    if meet is None:
        raise ParseError(f"no meet page link for {name!r}")
    start, end = _dates(dates, year, month)
    return activity_pb2.ActivityData(
        key=meet[1],
        name=name,
        kind=Kind.TIME_TRIAL if "Time Trial" in meet_type else Kind.MEET,
        start_date=start,
        end_date=end,
        host_name=club,
        province=province_code,
        course=COURSES.get(course, activity_pb2.COURSE_UNSPECIFIED),
        reported_state=STATES.get(state, ReportedState.REPORTED_STATE_UNSPECIFIED),
        reported_state_text=state,
        meet_type=meet_type,
        identifiers=[
            activity_pb2.Identifier(
                system=MEET_SYSTEM, value=meet[1], use=activity_pb2.Identifier.CANONICAL
            )
        ],
    )


def _dates(text: str, year: int, month: int) -> tuple[date_pb2.Date, date_pb2.Date]:
    """`Dec 4-6`, `Dec 5` or `Apr 29-May 2`, under the heading for `month` of `year`."""
    match = DATES.match(text)
    if match is None or match[1] not in MONTHS or (match[3] and match[3] not in MONTHS):
        raise ParseError(f"unreadable dates {text!r}")
    start_month = MONTHS[match[1]]
    start_year = year + (1 if start_month < month else 0)
    end_month = MONTHS[match[3]] if match[3] else start_month
    end_year = start_year + (1 if end_month < start_month else 0)
    start_day = int(match[2])
    end_day = int(match[4]) if match[4] else start_day
    try:  # date() rejects a day the month doesn't have, such as Feb 30
        start = date(start_year, start_month, start_day)
        end = date(end_year, end_month, end_day)
    except ValueError:
        raise ParseError(f"unreadable dates {text!r}") from None
    if end < start:
        raise ParseError(f"dates {text!r} end before they start")
    return (
        date_pb2.Date(year=start_year, month=start_month, day=start_day),
        date_pb2.Date(year=end_year, month=end_month, day=end_day),
    )
