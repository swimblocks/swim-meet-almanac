"""Tests for almanac_connector_swimming_ca, against saved listings (tests/fixtures/)."""

from datetime import date
from pathlib import Path

import pytest
from google.protobuf import struct_pb2
from swimblocks.almanac.v1 import activity_pb2, source_pb2

from almanac_collector.connector import FetchFailed, ParseError, find_connectors
from almanac_collector.testing import FixtureFetcher
from almanac_connector_swimming_ca import SwimmingCa, listing_url, parse_listing

FIXTURES = Path(__file__).parent / "fixtures"
LISTING = FIXTURES / "listing-ontario.html"
EMPTY = FIXTURES / "listing-ontario-2027-08.html"
CHALLENGE = FIXTURES / "listing-challenge.html"
TODAY = date(2026, 12, 4)


def source(**options) -> source_pb2.Source:
    struct = struct_pb2.Struct()
    struct.update(options)
    return source_pb2.Source(
        path="sources/swimming-ca-ontario", connector="swimming-ca", connector_options=struct
    )


ONTARIO = source(province="63456", provinceCode="CA-ON")


def by_key(snapshot):
    return {activity.key: activity for activity in snapshot.activities}


def months_are_empty(url: str) -> Path | None:
    return EMPTY if "month=20" in url else None


def test_found_by_its_entry_point():
    assert find_connectors()["swimming-ca"] is SwimmingCa


def test_reads_every_meet_on_the_listing():
    fetcher = FixtureFetcher({listing_url("63456"): LISTING}, fallback=months_are_empty)
    snapshot = SwimmingCa().collect(ONTARIO, fetcher, TODAY)
    assert len(snapshot.activities) == 32

    meet = by_key(snapshot)["62658"]
    assert meet.name == "2026 Murray Drudge Invitational"
    assert meet.kind == activity_pb2.ActivityData.MEET
    assert (meet.start_date.year, meet.start_date.month, meet.start_date.day) == (2026, 12, 4)
    assert (meet.end_date.month, meet.end_date.day) == (12, 6)
    assert meet.host_name == "North York Aquatic Club"
    assert meet.course == activity_pb2.SCM
    assert meet.province == "CA-ON"
    assert [(i.system, i.value) for i in meet.identifiers] == [
        ("https://almanac.swimblocks.org/identifiers/swimming-ca-meet", "62658")
    ]
    assert meet.page_uri == listing_url("63456")
    assert meet.page_revision == "fixtures/listing-ontario.html"


def test_keeps_each_meets_status_and_type():
    meets = {a.key: a for a in parse_listing(LISTING.read_bytes()).activities}
    state = activity_pb2.ActivityData.ReportedState
    seen = {
        key: (meets[key].reported_state, meets[key].reported_state_text, meets[key].meet_type)
        for key in ("62658", "62906", "62555", "62602")
    }
    assert seen == {
        "62658": (state.ACTIVE, "Active", "Invitational (open)"),
        "62906": (state.AWAITING_APPROVAL, "Awaiting Approval", "Invitational (closed)"),
        "62555": (state.LISTED, "Listed", "Invitational (open)"),
        "62602": (state.CANCELLED, "Cancelled", "Invitational (open)"),
    }


def test_keeps_a_status_it_does_not_know_as_text():
    html = LISTING.read_text(encoding="utf-8").replace(">Cancelled<", ">Postponed<")
    meet = {a.key: a for a in parse_listing(html).activities}["62602"]
    assert meet.reported_state == activity_pb2.ActivityData.REPORTED_STATE_UNSPECIFIED
    assert meet.reported_state_text == "Postponed"


def test_fetches_only_the_months_the_first_page_does_not_show():
    fetcher = FixtureFetcher({listing_url("63456"): LISTING}, fallback=months_are_empty)
    snapshot = SwimmingCa().collect(ONTARIO, fetcher, TODAY)
    # The first page shows Dec 2026 to Jul 2027; the selector goes on to Nov 2027.
    assert fetcher.asked == [listing_url("63456")] + [
        listing_url("63456", f"2027-{month:02d}-01") for month in (8, 9, 10, 11)
    ]
    assert len(snapshot.pages) == 5


def test_reads_dates_across_months_and_years():
    meets = {a.key: a for a in parse_listing(LISTING.read_bytes()).activities}
    across = meets["62667"]  # Apr 29-May 2
    assert (across.start_date.month, across.start_date.day) == (4, 29)
    assert (across.end_date.year, across.end_date.month, across.end_date.day) == (2027, 5, 2)
    one_day = meets["63339"]  # Dec 11
    assert one_day.start_date == one_day.end_date
    assert meets["62502"].start_date.year == 2027  # under the Jan 2027 heading


def test_kinds_and_courses():
    meets = {a.key: a for a in parse_listing(LISTING.read_bytes()).activities}
    assert meets["63339"].kind == activity_pb2.ActivityData.TIME_TRIAL  # Class II Time Trial
    assert meets["62024"].course == activity_pb2.LCM
    # Short Course/Long Course Meters is neither.
    assert meets["62502"].course == activity_pb2.COURSE_UNSPECIFIED


def test_a_national_meet_is_read_like_any_other():
    meet = {a.key: a for a in parse_listing(LISTING.read_bytes()).activities}["61954"]
    assert meet.name == "2026 Ontario Junior International"
    assert meet.host_name == "Swim Ontario"


def test_an_empty_listing_has_no_meets():
    listing = parse_listing(EMPTY.read_bytes())
    assert listing.activities == []
    assert listing.headings == set()


def test_an_empty_listing_that_does_not_say_so_fails_the_run():
    row = '<tr class="row-heading"><th class="tl tc" colspan="8">No Meets Found</th></tr>'
    html = EMPTY.read_text(encoding="utf-8").replace(row, "", 1)
    assert "No Meets Found" not in html
    with pytest.raises(ParseError, match="no meets and no 'No Meets Found'"):
        parse_listing(html)


def test_a_page_that_is_not_a_listing_fails_the_run():
    fetcher = FixtureFetcher({listing_url("63456"): CHALLENGE})
    with pytest.raises(ParseError, match="no meet listing table"):
        SwimmingCa().collect(ONTARIO, fetcher, TODAY)


def test_a_listing_without_its_month_selector_fails_the_run(tmp_path):
    html = LISTING.read_text(encoding="utf-8").replace('name="month"', 'name="renamed"', 1)
    (tmp_path / "listing.html").write_text(html, encoding="utf-8")
    fetcher = FixtureFetcher({listing_url("63456"): tmp_path / "listing.html"})
    with pytest.raises(ParseError, match="no month selector"):
        SwimmingCa().collect(ONTARIO, fetcher, TODAY)


def test_a_row_it_cannot_read_fails_the_run():
    broken = LISTING.read_text(encoding="utf-8").replace(">Dec 4-6<", ">Sometime<", 1)
    with pytest.raises(ParseError, match="unreadable dates 'Sometime'"):
        parse_listing(broken)


def test_a_month_that_fails_to_fetch_fails_the_run():
    fetcher = FixtureFetcher({listing_url("63456"): LISTING})
    with pytest.raises(FetchFailed):
        SwimmingCa().collect(ONTARIO, fetcher, TODAY)


def test_needs_a_province():
    with pytest.raises(ParseError, match="no province"):
        SwimmingCa().collect(source(), FixtureFetcher({}), TODAY)
