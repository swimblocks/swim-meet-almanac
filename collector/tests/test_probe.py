"""Tests for almanac_collector.probe, with a fake `get` or client instead of the service."""

from almanac_collector.fetch import SERVICE_URL_ENV, FetchError, Page
from almanac_collector.probe import LISTING_URL, probe, run, service_get

LISTING = """
<html><body>
  <a href="https://www.swimming.ca/swim-meet/63273/">Fall Splash</a>
  <a href="https://www.swimming.ca/swim-meet/63273/">Fall Splash (details)</a>
  <a href="/swim-meet/62657/">Winter Invitational</a>
  <a href="/events-results-hub/">Events hub</a>
</body></html>
"""


def fake_get(pages):
    calls = []

    def get(url):
        calls.append(url)
        return pages[url]

    get.calls = calls
    return get


def test_ok_when_listing_and_meet_page_load():
    get = fake_get(
        {
            LISTING_URL: (200, LISTING),
            "https://www.swimming.ca/swim-meet/63273/": (200, "<html>meet</html>"),
        }
    )
    result = probe(get)
    assert result.ok
    assert result.listing_status == 200
    assert result.meet_link_count == 2
    assert result.meet_url == "https://www.swimming.ca/swim-meet/63273/"
    assert result.meet_status == 200


def test_blocked_when_listing_returns_403():
    get = fake_get({LISTING_URL: (403, "Forbidden")})
    result = probe(get)
    assert not result.ok
    assert result.listing_status == 403
    assert result.meet_status is None
    assert get.calls == [LISTING_URL]


def test_not_ok_when_listing_has_no_meet_links():
    get = fake_get({LISTING_URL: (200, "<html><a href='/about/'>About</a></html>")})
    result = probe(get)
    assert not result.ok
    assert result.meet_link_count == 0


def test_not_ok_when_meet_page_is_blocked():
    get = fake_get(
        {
            LISTING_URL: (200, LISTING),
            "https://www.swimming.ca/swim-meet/63273/": (403, "Forbidden"),
        }
    )
    assert not probe(get).ok


def test_run_exits_1_and_says_blocked(capsys):
    assert run(fake_get({LISTING_URL: (403, "Forbidden")})) == 1
    out = capsys.readouterr().out
    assert "listing:    403" in out
    assert "BLOCKED" in out


def test_run_exits_1_when_a_fetch_fails(capsys):
    def get(url):
        raise FetchError(f"fetching {url}: CONNECT: refused")

    assert run(get) == 1
    assert "FAILED: fetching" in capsys.readouterr().out


def test_run_without_the_service_url_fails(capsys, monkeypatch):
    monkeypatch.delenv(SERVICE_URL_ENV, raising=False)
    assert run() == 1
    assert SERVICE_URL_ENV in capsys.readouterr().out


def test_service_get_fetches_through_the_client_and_prints_each_fetch(capsys):
    class FakeClient:
        def get(self, uri):
            return Page(
                uri=uri,
                status_code=200,
                final_uri=uri,
                content_type="text/html",
                content=b"<html>meet</html>",
                revision="resources/r/revisions/v",
                changed=True,
                cache_status="MISS",
            )

    assert service_get(FakeClient())(LISTING_URL) == (200, b"<html>meet</html>")
    assert "fetched:    200  MISS  resources/r/revisions/v" in capsys.readouterr().out
