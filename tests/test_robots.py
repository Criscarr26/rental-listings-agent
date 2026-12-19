import unittest
from types import SimpleNamespace

import requests

import tools

RULES = "User-agent: *\nDisallow: /buscar/\n"


class FakeWeb:
    """Answers robots.txt with a fixed status; every other page returns a short listing."""

    def __init__(self, status=200, unreachable=False):
        self.status, self.unreachable, self.pages = status, unreachable, []

    def get(self, url, timeout):
        if url.endswith("/robots.txt"):
            if self.unreachable:
                raise requests.ConnectionError("no route")
            return SimpleNamespace(status_code=self.status, ok=self.status < 400, text=RULES)
        self.pages.append(url)
        return SimpleNamespace(status_code=200, ok=True, text="<p>Apartment</p>")


class RobotsGateTests(unittest.TestCase):
    def fetch(self, web, path="/listing/1"):
        session = tools.FetchSession()
        session._session = web
        return session.fetch("https://listings.example" + path)["ok"]

    def test_rules_are_respected(self):
        web = FakeWeb()
        self.assertTrue(self.fetch(web))
        self.assertFalse(self.fetch(web, "/buscar/piantini"))
        self.assertEqual(web.pages, ["https://listings.example/listing/1"])

    def test_missing_rules_allow_the_page(self):
        self.assertTrue(self.fetch(FakeWeb(status=404)))

    def test_unknown_rules_stop_the_request(self):
        for web in (FakeWeb(status=503), FakeWeb(unreachable=True)):
            with self.subTest(status=web.status, unreachable=web.unreachable):
                self.assertFalse(self.fetch(web))
                self.assertEqual(web.pages, [])


if __name__ == "__main__":
    unittest.main()
