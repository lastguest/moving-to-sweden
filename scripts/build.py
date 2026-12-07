"""Build pre-rendered guides with only the Python standard library."""
from pathlib import Path
from html import escape
from itertools import product
from seo import entrance, metadata, discovery, public
from urllib.parse import quote
from diagrams import merge_figure, admin_figure

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
LANG = ["en", "it", "es", "fr", "de"]
NAMES = dict(zip(LANG, ["English", "Italiano", "Español", "Français", "Deutsch"]))
COUNTRIES = {"it": "it", "gb": "en", "es": "es", "fr": "fr", "de": "de"}
HOUSE = ["solo", "couple", "family"]
STATUS = ["choose", "eu", "nordic", "ch", "other", "uk", "wa"]

def rows(name):
    lines = (ROOT / "data" / (name + ".tsv")).read_text().splitlines()
    return [line.split("\t") for line in lines if line and not line.startswith("#")]

COPY = {r[0]: dict(zip(LANG, r[1:], strict=True)) for name in ("text", "life", "social", "updates", "deadlines") for r in rows(name)}
SOURCES = {key: (name, url) for key, name, url in rows("sources")}

def languages(c):
    return list(dict.fromkeys(["en", COUNTRIES[c]]))

def filename(c, h, s, l):
    return f"{c}-{h}-{s}-{l}.html"

LANDINGS = {(c,l):(title,description) for c,l,title,description in rows("landing")}

def page(c, h, s, l):
    def t(key):
        value = COPY[key][l]
        assert value != "—", (key, l)
        return escape(value)

    def field(key, values, selected, labels=None):
        options = "".join(f'<option value="{v}"{" selected" if v == selected else ""}>{labels[v] if labels else t(v)}</option>' for v in values)
        return f'<label>{t(key)}<select id="{key}">{options}</select></label>'

    def item(kind, key, *sources):
        links = " · ".join(f'<a href="{escape(SOURCES[k][1], quote=True)}">{escape(SOURCES[k][0])}</a>' for k in sources)
        return f'<article><b>{t(kind)}</b><p>{t(key)}</p><small>{links}</small></article>'

    sections = {}
    sections["departure"] = item("tip", c+"note", c)
    rights = {"choose": ("pending", []), "eu": ("eutext", ["eu"]), "ch": ("chtext", ["ch"]), "other": ("othertext", ["other","card"]), "uk": ("uktext", ["uk","card"]), "wa": ("watext", ["uk"]), "nordic": ("nordictext", ["register"])}
    msg, refs = rights[s]
    sections["rights"] = item("rule" if refs else "tip", msg, *refs)
    sections["arrival"] = item("rule","register","register") + item("tip","bank","bank") + item("tip","health","health") + item("tip","tax","register") + item("practice","queue") + item("rule","benefits","benefits")
    stages = "".join(f"<li>{stage}</li>" for stage in t("flow").split(" → "))
    sections["deadlines"] = (item("rule","filetax","filetax","late","correct")
        + item("rule","paypark","paypark","privatepark","penal")
        + item("tip","bill","bill") + f'<ol class="timeline">{stages}</ol>'
        + item("rule","record","record"))
    if c == "it":
        sections["deadlines"] += item("rule","appealit","art203","art204","polispark")
    sections["home"] = item("tip","rent") + item("practice","custom") + item("tip","work")
    sections["road"] = item("rule","priority","priority") + item("rule","speed","speed") + item("rule","winter","winter","belt") + item("tip","park","park","fog") + item("rule","licence","licence")
    sections["road"] += item("rule","merge","trafik")
    if c == "it":
        sections["road"] += item("tip","mergeit","aci","trafik")
        sections["road"] += merge_figure(l)
    sections["arrival"] = admin_figure(l) + sections["arrival"]
    caption = t("cross")
    bars = "".join(f'<rect x="180" y="{y}" width="28" height="6" fill="#ffffff"/>' for y in range(25,79,11))
    sections["road"] += item("rule","cross","trafik") + f'<figure><svg viewBox="0 0 340 90" role="img" aria-labelledby="cross-title cross-desc"><title id="cross-title">{caption.split("→")[0]}</title><desc id="cross-desc">{caption}</desc><rect x="8" y="22" width="324" height="62" fill="#5d6b70"/><rect x="62" y="25" width="118" height="54" fill="#8b3f25"/>{bars}<text x="93" y="59" style="fill:white">10 m</text><path d="M224 51h76m-8 -6 8 6 -8 6" stroke="white" fill="none" stroke-width="3"/></svg><figcaption>{caption}</figcaption></figure>' + item("rule","clean","sign","clean")
    actions = [h+"task"]
    if h == "family":
        actions.extend(["leave", "child"])
    sections["tasks"] = "".join(f'<label class="task"><input type="checkbox"><span>{t(a)}</span></label>' for a in actions)
    if h == "family":
        sections["tasks"] += " · ".join(f'<a href="{SOURCES[k][1]}">{SOURCES[k][0]}</a>' for k in ["family","leave"])
    filters = field("country",COUNTRIES,c) + field("house",HOUSE,h) + field("status",STATUS,s) + field("lang",languages(c),l,NAMES)
    nav = "".join(f'<a href="#{k}">{t(k)}</a>' for k in sections)
    content = "".join(f'<section id="{k}"><h2>{t(k)}</h2>{v}</section>' for k,v in sections.items())
    title, description = LANDINGS[c,l]
    meta = metadata(f"{title} · {COPY[h][l]} · {COPY[s][l]}",description,filename(c,h,s,l),l)
    start = entrance(c,l)
    share_label = {"en":"Share this guide by email","it":"Condividi la guida via email","es":"Compartir la guía por correo","fr":"Partager le guide par courriel","de":"Leitfaden per E-Mail teilen"}[l]
    mail = "mailto:?subject=" + quote(title) + "&amp;body=" + quote(public(filename(c,h,s,l)),safe="")
    return f'''<!doctype html><html lang="{l}"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{meta}<link rel="stylesheet" href="style.css"><script defer src="guide.js"></script>
<a class="skip" href="#guide">{t("skip")}</a><header><span class="flag" aria-hidden="true"></span><a href="{start}">Moving to Sweden</a></header>
<main><div class="hero"><h1>{t("title")}</h1><p>{t("intro")}</p></div><form id="filters">{filters}<button>{t("apply")} →</button></form>
<noscript><a href="routes.html">All guides / Tutte le guide / Guías / Guides / Leitfäden</a></noscript>
<div class="layout" id="guide"><nav>{nav}</nav><div>{content}</div></div></main><footer><p><a href="{mail}">{share_label}</a></p>{t("review")} · <time datetime="2026-12-07">2026-12-07</time><p>{t("notice")}</p></footer></html>'''

def build():
    OUT.mkdir(exist_ok=True)
    links = []
    for c in COUNTRIES:
        for h, s, l in product(HOUSE, STATUS, languages(c)):
            name = filename(c,h,s,l)
            (OUT/name).write_text(page(c,h,s,l))
            label = " · ".join(COPY[key][l] for key in [c,h,s])
            links.append(f'<li lang="{l}"><a href="{name}">{label} ({NAMES[l]})</a></li>')
    (OUT/"routes.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>All guides</title><meta name="robots" content="noindex,follow"><link rel="stylesheet" href="style.css"><main><h1>All guides</h1><ul>'+"".join(links)+'</ul></main></html>')
    for (c,l),(title,description) in LANDINGS.items():
        path = entrance(c,l)
        alts = {code:entrance(c,code) for code in languages(c)}
        head = metadata(title,description,path,l,alts)
        local = COPY[c+"note"][l]
        name, source = SOURCES[c]
        routes = "".join(f'<li><a href="{filename(c,h,"choose",l)}">{COPY[h][l]}</a></li>' for h in HOUSE)
        focus, status, source_key = {
            "it": ("appealit","choose","polispark"),
            "gb": ("watext","wa","uk"),
            "de": ("register","choose","register"),
            "es": ("bank","choose","bank"),
            "fr": ("familytask","choose","family"),
        }[c]
        section = {"it":"deadlines","gb":"rights","de":"arrival","es":"arrival","fr":"tasks"}[c]
        family = "family" if c == "fr" else "solo"
        authority, address = SOURCES[source_key]
        highlight = f'<section><h2>{COPY[section][l]}</h2><p>{escape(COPY[focus][l])}</p><a href="{address}">{authority}</a> · <a href="{filename(c,family,status,l)}#{section}">{COPY["apply"][l]}</a></section>'
        other = " · ".join(f'<a lang="{code}" href="{entrance(origin,code)}">{escape(label)}</a>' for (origin,code),(label,_) in LANDINGS.items() if (origin,code)!=(c,l))
        (OUT/path).write_text(f'''<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">{head}<link rel="stylesheet" href="style.css"></head><body><header><span class="flag" aria-hidden="true"></span>Moving to Sweden</header><main><div class="hero"><h1>{escape(title)}</h1><p>{escape(description)}</p></div><section><h2>{COPY["departure"][l]}</h2><p>{escape(local)}</p><a href="{escape(source,quote=True)}">{escape(name)}</a></section><section><h2>{COPY["house"][l]}</h2><p>{COPY["pending"][l]}</p><ul>{routes}</ul></section>{highlight}<nav aria-label="{COPY["country"][l]}">{other}</nav></main></body></html>''')
    discovery(OUT,[entrance(c,l) for c,l in LANDINGS])
    for name in ["style.css", "guide.js"]:
        (OUT/name).write_bytes((ROOT/name).read_bytes())

if __name__ == "__main__":
    build()
