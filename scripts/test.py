"""Validate rendered guides and relative links in every supported combination."""
import re
import unittest
from html import unescape
from html.parser import HTMLParser
from itertools import product
from urllib.parse import urlsplit
from build import build, topics, COUNTRIES, HOUSE, STATUS, OUT, COPY, GLOSSARY, languages, filename
from legacy_anchors import ANCHORS, definitions

ARTICLES = {
    "notices": "multa-parcheggio.html",
    "recycle": "imballaggi.html",
    "permissions": "verificare-locatore.html",
    "italiano": "italiano-a-scuola.html",
}


def plain(markup):
    return unescape(re.sub(r"<[^>]*>", "", markup)).strip()


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.details = 0
        self.taps = {}
        self.lang = None
        self.html = (OUT/path).read_text(encoding="utf-8")
        self.feed(self.html)
        self.close()
        # A match in a serialized search record is not a visible answer or a link.
        self.body = re.sub(r"<script\b.*?</script>", "", self.html, flags=re.S)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            if a["id"] in self.ids:
                raise AssertionError(f'Duplicate ID {a["id"]}')
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a["lang"]
        if tag == "details":
            self.details += 1
        if tag == "a":
            url = a["href"]
            self.taps.setdefault(url, self.details + 1)
            self.taps[url] = min(self.taps[url], self.details + 1)
        if tag in ("link", "a", "img") or (tag == "script" and "src" in a):
            self.links.append(a.get("href") or a["src"])

    def handle_endtag(self, tag):
        if tag == "details":
            self.details -= 1


class GuideTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        paths = ["guida.html", "routes.html", *{e["href"].split("#")[0] for e in topics().values()}]
        paths += [filename("it", h, s, "it") for h, s in product(HOUSE, STATUS)]
        cls.pages = {name: Page(name) for name in paths}

    def test_all_relative_links(self):
        for name, page in self.pages.items():
            for url in set(page.links):
                link = urlsplit(url)
                if link.scheme in {"https", "mailto"}:
                    continue
                target = link.path or name
                with self.subTest(page=name, url=url):
                    self.assertFalse(link.scheme or link.netloc or target.startswith("/"))
                    self.assertTrue((OUT/target).is_file())
                    if link.fragment:
                        self.assertIn(link.fragment, self.pages[target].ids)

    def test_published_fragments(self):
        self.assertEqual(len(HOUSE) * len(STATUS), 21)
        for h, s in product(HOUSE, STATUS):
            name = f"it-{h}-{s}-it.html"
            with self.subTest(page=name):
                page = self.pages[name]
                self.assertEqual(ANCHORS - page.ids, set())
                if h == "family":
                    self.assertIn("pramnaps", page.ids)
                entries = {key: (plain(term), plain(desc)) for key, term, desc in
                           re.findall(r'<dt [^>]*id="([^"]+)">(.*?)</dt>\s*<dd>(.*?)</dd>',
                                      page.body, re.S)}
                for key, term in definitions(h, s):
                    self.assertIn(key, entries.keys(), key)
                    self.assertEqual(entries[key][0], term, key)
                    self.assertIn(GLOSSARY[term][1]["it"], entries[key][1], key)

    def test_global_index(self):
        home = self.pages["index.html"]
        self.assertTrue({"paths", "argomenti", "lookup", "search-index"} <= home.ids)
        self.assertIn("Mi sto trasferendo", home.body)
        self.assertIn("Cerca un argomento", home.body)
        links = {k: item["href"] for k, item in topics().items()}
        self.assertEqual(len(set(links.values())), len(links))
        for key, url in links.items():
            self.assertIn(url, home.links, key)
            self.assertLessEqual(home.taps[url], 2)
            self.assertFalse(url.startswith('guida.html'))
            if key != "checklist":
                target = self.pages[url.split("#")[0]]
                self.assertEqual(target.body.count("<h1>"), 1)
                self.assertIn('class="share"', target.body)
                self.assertIn(f'<aside class="related"><h2>{topics()[key]["group"]}</h2>', target.body)
                body, related = target.body.split('<aside class="related">')
                links_in_body = set(re.findall(r'href="([^"]+)"', body.split('</h1>', 1)[1]))
                links_below = set(re.findall(r'href="([^"]+)"', related.split('</aside>', 1)[0]))
                self.assertFalse(links_in_body & links_below, key)
                self.assertIn('class="open-search"', target.body)
                self.assertIn('href="index.html#argomenti"', target.body)
                for ident in re.findall(r'<a class="term-ref" href="#([^"]+)', target.body):
                    self.assertIn(ident, target.ids)
                if "#" in url:
                    self.assertIn(f'<h2 id="{key}">', target.body)
        for topic, target in ARTICLES.items():
            self.assertEqual(links[topic], target)
            self.assertEqual(home.taps[target], 1)
        manual = self.pages["guida.html"].body
        for key in re.findall(r'class="subchapter" id="([^"]+)"', manual):
            self.assertIn(key, links)
        for h, s in product(HOUSE, STATUS):
            page = self.pages[filename("it", h, s, "it")]
            self.assertTrue(set(links.values()).issubset(page.links))

    def test_decision_pages(self):
        for topic, anchors in {"notices": ["pubblico", "privato", "esempio", "falso"],
                               "permissions": ["inquilino", "cooperativa", "identita"]}.items():
            page = self.pages[ARTICLES[topic]]
            menu = page.body.split('<nav class="decision"', 1)[1].split('</nav>', 1)[0]
            self.assertLess(page.body.index(menu), page.body.index('class="callout'))
            for anchor in anchors:
                self.assertIn(f'href="#{anchor}"', menu)
                self.assertIn(anchor, page.ids)
        self.assertIn('href="cercare-casa.html"', self.pages[ARTICLES["permissions"]].body)
        self.assertIn('href="scuola.html"', self.pages[ARTICLES["italiano"]].body)

    def test_checklists(self):
        profiles = {}
        for h, s in product(HOUSE, STATUS):
            body = self.pages[filename("it", h, s, "it")].body
            steps = re.findall(r'<div class="step">(.*?)</div>', body)
            ids = set(re.findall(r'data-task="([^"]+)"', body))
            self.assertEqual(len(steps), len(ids))
            self.assertEqual(body.count('class="stage"'), 4)
            self.assertIn('id="reset"', body)
            for row in steps:
                self.assertEqual(row.count("<input "), 1)
                self.assertEqual(row.count("<a "), 1)
                self.assertIn('</label><a href=', row)
            self.assertEqual(profiles.setdefault(h, ids), ids)
        common = set.intersection(*profiles.values())
        self.assertTrue({"residence","insurance","landlord","keys","doctor"} <= common)
        self.assertIn("school-place", profiles["family"] - profiles["solo"] - profiles["couple"])
        self.assertIn("partner-docs", profiles["couple"] - profiles["solo"] - profiles["family"])
        self.assertIn("budget", profiles["solo"] - profiles["couple"] - profiles["family"])

    def test_articles(self):
        for topic, key in {"notices": "paypark", "recycle": "findpack",
                           "italiano": "askclass", "permissions": "rentapproval"}.items():
            with self.subTest(topic=topic):
                page = self.pages[ARTICLES[topic]]
                self.assertEqual(page.lang, "it")
                self.assertEqual(len(re.findall(r"<h1\b", page.body)), 1)
                self.assertIn(COPY[key]["it"], plain(page.body.replace(" †", "")))
                self.assertIn("Regola ufficiale", page.body)
                self.assertIn("Consiglio pratico", page.body)
                self.assertIn('class="reference"', page.body)
        self.assertIn("pant.html", self.pages[ARTICLES["recycle"]].links)

    def test_routes(self):
        for c in COUNTRIES:
            for h, s, l in product(HOUSE, STATUS, languages(c)):
                with self.subTest(country=c, household=h, status=s, language=l):
                    name = filename(c,h,s,l)
                    if (c,l) != ("it","it"):
                        html = (OUT/name).read_text(encoding="utf-8")
                        self.assertIn("Edizione sospesa",html)
                        self.assertIn("noindex",html)
                        self.assertNotIn('class="reading"',html)
                        continue
                    parsed = self.pages[name]
                    html = parsed.body
                    self.assertEqual(len(re.findall(r"<h1\b", html)), 1)
                    for topic in re.findall(r'<section id="[^"]+">(.*?)</section>',html,re.S):
                        heading = re.search(r"<h2>(.*?)</h2>",topic)[1]
                        children = re.findall(r"<h3><span>[^<]+</span> (.*?)</h3>",topic)
                        self.assertNotIn(heading.casefold(),[v.casefold() for v in children])
                        self.assertEqual(len(children),len(set(children)))
                        self.assertNotEqual(len(children),1)
                    self.assertEqual(parsed.lang,l)
                    self.assertNotIn("<select",html)
                    prose = unescape(re.sub(r'<[^>]+>', '', re.sub(r'<sup aria-hidden="true"> †</sup>','',html)))
                    self.assertIn(COPY[h+"task"][l], prose)
                    self.assertEqual(COPY["child"][l] in prose,h=="family")
                    self.assertIn(COPY[c+"note"][l],prose)
                    self.assertIn("deadlines", parsed.ids)
                    self.assertIn(COPY["record"][l],prose)
                    self.assertIn(COPY["flow"][l].split(" → ")[-1],prose)
                    for topic, target in ARTICLES.items():
                        if topic == "italiano" and h != "family":
                            continue
                        anchor = "tasks" if topic == "italiano" else topic
                        block = html.split(f'id="{anchor}"',1)[1].split('</section>',1)[0]
                        self.assertIn(f'href="{target}"', block, name)
                        if topic == "permissions":
                            self.assertIn('href="#lavori"', block)

    def test_editorial_terms(self):
        from build import PUBLIC_EDITIONS
        from lexicon import TITLE
        for c,lang in PUBLIC_EDITIONS:
            html = self.pages[filename(c, "family", "other", lang)].body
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
        from build import PUBLIC_EDITIONS
        for country,language in PUBLIC_EDITIONS:
            markup = self.pages[filename(country, "solo", "eu", language)].body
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
        sitemap = ElementTree.parse(OUT/"sitemap.xml")
        listed = {node.text for node in sitemap.findall("./{*}url/{*}loc")}
        expected = {"index.html", "multa-parcheggio.html", "imballaggi.html",
                    "italiano-a-scuola.html", "verificare-locatore.html"}
        self.assertEqual(listed, {public(name) for name in expected})
        self.assertEqual(len(sitemap.findall("./{*}url")), len(expected))
        for path in OUT.glob("*.html"):
            html = path.read_text()
            if "<html" not in html:  # Plain-text Google ownership file.
                continue
            self.assertEqual("noindex" not in html, path.name in expected, path.name)
            if path.name in expected:
                self.assertIn(f'rel="canonical" href="{public(path.name)}"', html)
        for c,l in LANDINGS:
            page = self.pages[entrance(c,l)].body
            self.assertIn(f'rel="canonical" href="{public(entrance(c,l))}"',page)
            for household in HOUSE:
                self.assertIn(f'href="{filename(c,household,"choose",l)}#tasks"',page)
            self.assertNotIn("noindex",page)
            self.assertNotIn("hreflang",page)
            self.assertNotIn("country-tabs",page)
            for h in HOUSE:
                for s in STATUS:
                    variant = self.pages[filename(c,h,s,l)].body
                    self.assertIn('content="noindex,follow"',variant)
                    self.assertIn('mailto:?',variant)
        self.assertIn("noindex", self.pages["routes.html"].body)

if __name__ == "__main__":
    unittest.main()
