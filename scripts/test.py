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
                        elif not url.startswith(("https://","mailto:")):
                            self.assertTrue((OUT/url).is_file())

    def test_editorial_terms(self):
        from build import glossary, GLOSSARY, SOURCES, LANG
        from terms import PASSAGES
        build()
        for key, terms in PASSAGES.items():
            for lang in LANG:
                markup = glossary(key,lang)
                self.assertIn("<summary>",markup)
                for term in terms:
                    source, definitions = GLOSSARY[term]
                    self.assertIn(SOURCES[source][1],markup)
                    self.assertIn(definitions[lang],markup)
        for c in COUNTRIES:
            for lang in languages(c):
                page = (OUT/filename(c,"family","other",lang)).read_text()
                for key in ["register","health","familytask","digital","bill","paypark"]:
                    self.assertIn(f'data-passage="{key}"',page)
                for text in ["Samordningsnummer","XXX–XXXX","Swish","Min myndighetspost",'class="callout tip"','class="callout practice"','class="callout rule"']:
                    self.assertIn(text,page)
                self.assertIn(COPY["coordlabel"][lang],page)

    def test_search_entrances(self):
        from xml.etree import ElementTree
        from seo import public, entrance
        from build import LANDINGS
        build()
        sitemap = ElementTree.parse(OUT/"sitemap.xml")
        listed = {node.text for node in sitemap.findall("./{*}url/{*}loc")}
        self.assertEqual(listed,{public(entrance(c,l)) for c,l in LANDINGS})
        for c,l in LANDINGS:
            page = (OUT/entrance(c,l)).read_text()
            self.assertIn(f'rel="canonical" href="{public(entrance(c,l))}"',page)
            self.assertNotIn("noindex",page)
            for code in languages(c):
                self.assertIn(f'hreflang="{code}" href="{public(entrance(c,code))}"',page)
            for h in HOUSE:
                for s in STATUS:
                    variant = (OUT/filename(c,h,s,l)).read_text()
                    self.assertIn('content="noindex,follow"',variant)
                    self.assertIn('mailto:?',variant)
        self.assertIn("noindex",(OUT/"routes.html").read_text())

if __name__ == "__main__":
    unittest.main()
