"""Validate rendered guides and relative links in every supported combination."""
import unittest
from html.parser import HTMLParser
from itertools import product
from build import build, COUNTRIES, HOUSE, STATUS, OUT, COPY, languages, filename

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.selected = []
        self.lang = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a["lang"]
        if tag == "option" and "selected" in a:
            self.selected.append(a["value"])
        if tag in ["link","a","script"]:
            self.links.append(a.get("href") or a["src"])

class GuideTest(unittest.TestCase):
    def test_routes(self):
        build()
        for c in COUNTRIES:
            for h, s, l in product(HOUSE, STATUS, languages(c)):
                with self.subTest(country=c, household=h, status=s, language=l):
                    html = (OUT/filename(c,h,s,l)).read_text()
                    parsed = Page()
                    parsed.feed(html)
                    self.assertEqual(parsed.lang,l)
                    self.assertEqual(parsed.selected,[c,h,s,l])
                    self.assertIn(COPY[h+"task"][l], html)
                    self.assertEqual(COPY["child"][l] in html,h=="family")
                    self.assertIn(COPY[c+"note"][l],html)
                    self.assertIn("deadlines", parsed.ids)
                    self.assertIn(COPY["record"][l],html)
                    self.assertIn(COPY["flow"][l].split(" → ")[-1],html)
                    for url in parsed.links:
                        if url.startswith("#"):
                            self.assertIn(url[1:],parsed.ids)
                        elif not url.startswith("https://"):
                            self.assertTrue((OUT/url).is_file())

if __name__ == "__main__":
    unittest.main()
