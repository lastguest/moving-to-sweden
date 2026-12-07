"""Validate rendered guides and relative links in every supported combination."""
import unittest
import re
from html import unescape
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
                    if (c,l) != ("it","it"):
                        self.assertIn("Edizione sospesa",html)
                        self.assertIn("noindex",html)
                        self.assertNotIn('class="reading"',html)
                        continue
                    self.assertEqual(html.count("<h1>"),1)
                    for topic in re.findall(r'<section id="[^"]+">(.*?)</section>',html,re.S):
                        heading = re.search(r"<h2>(.*?)</h2>",topic)[1]
                        children = re.findall(r"<h3><span>[^<]+</span> (.*?)</h3>",topic)
                        self.assertNotIn(heading.casefold(),[v.casefold() for v in children])
                        self.assertEqual(len(children),len(set(children)))
                        self.assertNotEqual(len(children),1)
                    parsed = Page()
                    parsed.feed(html)
                    self.assertEqual("pramnaps" in parsed.ids, h == "family")
                    self.assertEqual("#pramnaps" in parsed.links, h == "family")
                    self.assertEqual("shoes" in parsed.ids, c == "it")
                    self.assertEqual("#shoes" in parsed.links, c == "it")
                    self.assertEqual(parsed.lang,l)
                    self.assertNotIn("<select",html)
                    prose = unescape(re.sub(r'<[^>]+>', '', re.sub(r'<sup aria-hidden="true"> †</sup>','',html)))
                    self.assertIn(COPY[h+"task"][l], prose)
                    self.assertEqual(COPY["child"][l] in prose,h=="family")
                    self.assertIn(COPY[c+"note"][l],prose)
                    self.assertIn("deadlines", parsed.ids)
                    self.assertIn(COPY["record"][l],prose)
                    self.assertIn(COPY["flow"][l].split(" → ")[-1],prose)
                    for url in parsed.links:
                        if url.startswith("#"):
                            self.assertIn(url[1:],parsed.ids)
                        elif not url.startswith(("https://","mailto:")):
                            self.assertTrue((OUT/url.split("?",1)[0]).is_file())

    def test_editorial_terms(self):
        from build import PUBLIC_EDITIONS, page
        from lexicon import TITLE
        for c,lang in PUBLIC_EDITIONS:
            html = page(c,"family","other",lang)
            for section in html.split('<div class="subchapter" id="')[1:]:
                body = section.split('</section>')[0]
                targets = re.findall(r'class="term-ref" href="#([^"]+)',body)
                if targets:
                    self.assertEqual(len(targets),body.count('<sup aria-hidden="true"> †</sup>'))
                    self.assertEqual(body.count('class="chapter-gloss"'),1)
                    self.assertIn(f'<h4>{TITLE[lang]}</h4>',body)
                    for target in set(targets):
                        self.assertEqual(body.count(f'id="{target}"'),1)
            self.assertIn('<strong>',html)
            self.assertIn('<i lang="sv">',html)
            self.assertNotIn(COPY["coordlabel"][lang],html)

    def test_motorway_comparison(self):
        from merge import SCENES
        from build import PUBLIC_EDITIONS, page
        for country,language in PUBLIC_EDITIONS:
            markup = page(country,"solo","eu",language)
            self.assertIn('id="motorway-merge"',markup)
            self.assertNotIn("merge-player",markup)
            self.assertEqual(markup.count('class="turn-signal"'),4)
            for key in ["mi2","mi3","ms2","ms3","mcaution"]:
                self.assertIn(COPY[key][language],markup)
        for country,(a,y,b) in [(k,v[-1]) for k,v in SCENES.items()]:
            self.assertEqual(y,44)
            self.assertEqual(a<b,country=="it")
            self.assertGreater(abs(a-b),33)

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
            self.assertNotIn("<form",page)
            for household in HOUSE:
                self.assertIn(f'href="{filename(c,household,"choose",l)}"',page)
            self.assertNotIn("noindex",page)
            self.assertNotIn("hreflang",page)
            self.assertNotIn("country-tabs",page)
            for h in HOUSE:
                for s in STATUS:
                    variant = (OUT/filename(c,h,s,l)).read_text()
                    self.assertIn('content="noindex,follow"',variant)
                    self.assertIn('mailto:?',variant)
        self.assertIn("noindex",(OUT/"routes.html").read_text())

if __name__ == "__main__":
    unittest.main()
