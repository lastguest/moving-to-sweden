"""Public entrance pages and search metadata. Paths stay relative for offline use."""
from html import escape
from xml.etree import ElementTree as ET

BASE = "https://lastguest.github.io/moving-to-sweden/"
INDEXABLE_PAGES = ("index.html", "multa-parcheggio.html", "imballaggi.html",
                   "italiano-a-scuola.html", "verificare-locatore.html")
ORIGINS = {"it":"italy","gb":"england","es":"spain","fr":"france","de":"germany"}

def entrance(country, language):
    if (country, language) == ("it", "it"):
        return "index.html"
    return f"from-{ORIGINS[country]}-{language}.html"

def public(path):
    return BASE + ("" if path == "index.html" else path)

def metadata(title, description, path, language, alternates=None):
    url = public(path)
    parts = [f'<title>{escape(title)}</title>',
             f'<meta name="description" content="{escape(description, quote=True)}">',
             f'<link rel="canonical" href="{url}">',
             '<meta property="og:type" content="website">',
             f'<meta property="og:title" content="{escape(title, quote=True)}">',
             f'<meta property="og:description" content="{escape(description, quote=True)}">',
             f'<meta property="og:url" content="{url}">',
             '<meta property="og:site_name" content="Guida pratica alla vita in Svezia">']
    if alternates is not None:
        for code, target in alternates.items():
            parts.append(f'<link rel="alternate" hreflang="{code}" href="{public(target)}">')
    if path not in INDEXABLE_PAGES:
        parts.append('<meta name="robots" content="noindex,follow">')
    return "".join(parts)

def discovery(out, paths):
    root = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in paths:
        ET.SubElement(ET.SubElement(root, "url"), "loc").text = public(path)
    ET.ElementTree(root).write(out/"sitemap.xml", encoding="utf-8", xml_declaration=True)
    (out/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
