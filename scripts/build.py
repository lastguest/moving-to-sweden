"""Build pre-rendered guides with only the Python standard library."""
from pathlib import Path
from functools import lru_cache
import re
from navigation import PAGES, COLLECTIONS, catalogue, directory, symbol, search_field, search_script
from checklist import checklist, family_topics
from hashlib import sha256
from html import escape
from itertools import product
from lexicon import annotate
from terms import icon
from seo import INDEXABLE_PAGES, entrance, metadata, discovery, public
from urllib.parse import quote
from merge import merge_figure
from diagrams import admin_figure, building_plate, payment_plate
from articles import ARTICLES, article_content, article_link

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
CSS_BYTES = (ROOT / "style.css").read_bytes()
CSS_PATH = f"assets/style-{sha256(CSS_BYTES).hexdigest()[:12]}.css"
HEAD_ASSETS = (f'<link rel="stylesheet" href="{CSS_PATH}">'
               '<link rel="icon" type="image/png" sizes="32x32" href="assets/guida-32.png">'
               '<link rel="icon" type="image/svg+xml" sizes="any" href="assets/guida-icona.svg">')
LANG = ["en", "it", "es", "fr", "de"]
NAMES = dict(zip(LANG, ["English", "Italiano", "Español", "Français", "Deutsch"]))
COUNTRIES = {"it": "it", "gb": "en", "es": "es", "fr": "fr", "de": "de"}
HOUSE = ["solo", "couple", "family"]
STATUS = ["choose", "eu", "nordic", "ch", "other", "uk", "wa"]

def rows(name):
    lines = (ROOT / "data" / (name + ".tsv")).read_text(encoding="utf-8").splitlines()
    return [line.split("\t") for line in lines if line and not line.startswith("#")]

COPY = {r[0]: dict(zip(LANG, r[1:], strict=True)) for name in ("text", "life", "social", "updates", "deadlines", "interface", "merge", "chapters") for r in rows(name)}
SOURCES = {key: (name, url) for key, name, url in rows("sources")}

GLOSSARY = {term: (source, dict(zip(LANG, meanings, strict=True)))
            for term,source,*meanings in rows("glossary")}

def source_link(key):
    label, url = SOURCES[key]
    return f'<a class="reference" href="{escape(url, quote=True)}">{icon("reference")}{escape(label)}</a>'

def glossary(key, lang):
    return f'<!--terms:{key}-->'

def chapter(fragment, key, lang):
    return annotate(fragment,key,lang,GLOSSARY,source_link)

FOCUS = {key:dict(zip(LANG,phrases,strict=True)) for key,*phrases in rows("emphasis")}
def emphasis(key, lang, value):
    phrase = escape(FOCUS.get(key,{}).get(lang,""))
    if phrase:
        assert phrase in value, (key,lang)
        return value.replace(phrase,f"<strong>{phrase}</strong>",1)
    return value

def languages(c):
    return list(dict.fromkeys(["en", COUNTRIES[c]]))

def filename(c, h, s, l):
    return f"{c}-{h}-{s}-{l}.html"

ARCHIVED_LANDINGS = {(c,l):(title,description) for c,l,title,description in rows("landing")}

PUBLIC_EDITIONS = {("it","it")}
LANDINGS = {pair:ARCHIVED_LANDINGS[pair] for pair in PUBLIC_EDITIONS}

MAP_WATERMARK = '<img class="map-watermark" src="assets/italia-svezia.svg" width="290" height="365" alt="" aria-hidden="true">'

def masthead(home, profile):
    base = "" if home else "index.html"
    target = "#tasks" if profile else base + "#paths"
    return f"""<header class="mast"><a class="brand" href="index.html">
<img src="assets/guida-logo.png" alt="" width="34" height="40">Italia <span>→</span> Svezia</a>
<nav aria-label="Navigazione principale"><button class="open-search" type="button" hidden>{symbol("search")}Cerca</button>
<a href="{base}#argomenti">{symbol("index")}Indice</a>
<a class="my-list" href="{target}">{symbol("check")}Checklist</a></nav></header>"""


def document(meta, content, footer, *, home=False, profile=False):
    search = "" if home else f"""<dialog aria-labelledby="search-title">
<div class="search-head"><h2 id="search-title">Cerca nella guida</h2>
<form method="dialog"><button>Chiudi</button></form></div>
{search_field()}<a href="index.html#argomenti">Tutti gli argomenti →</a></dialog>"""
    return f"""<!doctype html><html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{meta}{HEAD_ASSETS}<script defer src="indice.js?v=1" id="search-index"></script>
<script defer src="search.js?v=1"></script><script defer src="guide.js?v=5"></script></head><body>
<a class="skip" href="#guide">Vai alla guida</a>{masthead(home, profile)}
<main id="guide">{content}</main><footer>{footer}</footer>{search}</body></html>"""


def editorial(l):
    def t(key):
        value = COPY[key][l]
        assert value != "—", (key, l)
        return escape(value)

    def item(kind, key, *sources):
        links = " · ".join(source_link(k) for k in sources)
        booking = ""
        if key == "register":
            booking = f'<p><a class="action" href="https://ssc.nemoq.se/booking/booking/index/ssc">{icon("action")}{t("booking")}</a></p>'
        if key == "digital":
            destinations = {"Kivra":"https://accounts.kivra.com/register/user?locale=en",
                            "Min myndighetspost":"https://minmyndighetspost.se/omdinbrevlada/skaffabrevlada.4.48f32b51197944adb233ed.html"}
            booking = "<p>" + " · ".join(f'<a class="action" href="{url}">{icon("action")}{t("mailaction")} · {name}</a>' for name,url in destinations.items()) + "</p>"
        return f'<article class="callout {kind}"><b>{t(kind)}</b><p>{emphasis(key,l,t(key))}</p><small>{links}</small>{glossary(key,l)}{booking}</article>'


    return t, item

def renovation(item):
    return (item("rule", "renovation", "brflaw")
            + '<p><a href="#neighbours">Avvisare i vicini e controllare gli orari →</a></p>')


def residence(s, item):
    rights = {"choose": ("pending", []), "eu": ("eutext", ["eu"]), "ch": ("chtext", ["ch"]), "other": ("othertext", ["other","card"]), "uk": ("uktext", ["uk","card"]), "wa": ("watext", ["uk"]), "nordic": ("nordictext", ["register"])}
    msg, refs = rights[s]
    return item("rule" if refs else "tip", msg, *refs)


def sections_for(c, h, s, l):
    t, item = editorial(l)
    sections = {}
    sections["departure"] = item("tip", c+"note", c) + f'<p>{article_link("jobsearch")}</p><p>{article_link("firstrent")}</p>'
    sections["rights"] = residence(s, item)
    swish_example = f'<figure class="specimen"><figcaption><b>{t("sample")}</b><h3>{t("swishdemo")}</h3></figcaption><dl><dt lang="sv">Mottagare</dt><dd>{t("fiction")} · {t("payee")}</dd><dt lang="sv">Belopp</dt><dd>85 SEK · {t("amount")}</dd></dl></figure>'
    apps = [("Swish","563204724","se.bankgirot.swish"),("BankID","433151512","com.bankid.bus"),
            ("Kivra","588705123","com.kivra.Kivra"),("1177","1441948105","se.vardguiden1177")]
    def store_links(app):
        name, ios, play = app
        return (f'<a class="action" href="https://apps.apple.com/app/id{ios}">{icon("action")}{name} · iOS</a> · '
                f'<a class="action" href="https://play.google.com/store/apps/details?id={play}">{icon("action")}{name} · Android</a>')
    phone = f'<div class="phone"><span>Swish</span><strong>{t("verify")}</strong><dl><dt lang="sv">Mottagare</dt><dd>{t("fiction")}</dd><dt lang="sv">Belopp</dt><dd>85 SEK</dd></dl><small>Mobile BankID</small></div>'
    swish_example = swish_example.replace("<dl>",phone+"<dl>",1).replace(t("sample"),t("mockup"))
    swish_example += store_links(apps[0]) + f'<details class="gloss"><summary>{t("apphelp")}</summary><p>{t("storecheck")}</p><ul>'+ "".join(f'<li>{store_links(app)}</li>' for app in apps[1:]) + f'</ul><p>{t("region")}</p>{source_link("appleregion")} · {source_link("playregion")}</details>'
    sections["arrival"] = [
        ("identity", item("rule","register","register","coord") + item("tip","jobaddress","jobworker") + item("practice","queue") + admin_figure(l)
         + item("rule", "residentcard", "polisid", "skvid")
         + item("tip", "bankcheck", "bankfaq", "sebid")),
        ("mobile", item("tip","sim","prepaid") + item("tip","keepnumber","port","bank")),
        ("payments", item("tip","bank","bank") + item("tip","swish","swish") + swish_example),
        ("coverage", item("tip","health","health")),
        ("primarycare", item("rule","primaryphone","careline") + item("tip","primarychoice","carecontact") + item("tip","primarycost","carecost") + '<p><a class="action" href="https://www.1177.se/hitta-vard/">' + icon("action") + 'Cerca un centro sanitario</a> · Fonti verificate l’8 dicembre 2026</p>'),
        ("allowances",item("rule","benefits","benefits")),
        ("mail", item("tip","digital","mailbox","kivra","myndpost"))]
    stages = "".join(f"<li>{stage}</li>" for stage in t("flow").split(" → "))
    invoice_fields = [("Betalningsmottagare","payee",t("fiction")),("Belopp","amount","240 SEK"),
                      ("Förfallodatum","date","20XX–MM–DD"),("Bankgiro","recipient","XXX–XXXX"),
                      ("OCR / referensnummer","reference","XXXX XXXX")]
    invoice_rows = "".join(f'<dt lang="sv">{sw}</dt><dd><strong>{value}</strong><span>{t(label)}</span></dd>' for sw,label,value in invoice_fields)
    example = f'<figure class="specimen"><figcaption><b>{t("sample")}</b><h3>{t("facsimile")}</h3></figcaption>{payment_plate(t)}<dl class="key-fields">{invoice_rows}</dl>{source_link("invoice")} · {source_link("giro")}</figure>'
    notices = ('<p>Controlla se hai ricevuto una parkeringsanmärkning (avviso pubblico) '
               'o una kontrollavgift (addebito privato).</p>'
               f'<p>{article_link("notices")}</p>'
               f'<p id="slip-title"><a id="slip-desc" href="{ARTICLES["notices"][0]}#esempio">'
               'Riconoscere l’avviso sul facsimile →</a></p>' + glossary("noticeguide", l))
    sections["deadlines"] = [
        ("payroll", item("rule","withheld","payrolltax")),
        ("filing", item("rule","threshold","filinglimit","skv434","who") + item("tip","prefilled","filetax","fromabroad") + item("rule","calendarcycle","dates26","datesnow") + item("rule","filetax","late","correct")),
        ("settlement", item("rule","finalbill","taxrefund","dates26") + item("tip","taxexample")),
        ("trader", item("rule","businessprepay","soletrader")),
        ("bills", item("tip","inboxdue","mailbox") + item("tip","bill","bill") + example),
        ("recovery", f'<ol class="timeline">{stages}</ol>' + item("rule","record","record"))]
    role_rows = "".join(f'<dt lang="sv">{name}</dt><dd>{t(key)}</dd>' for name,key in [
        ("Hyresrätt","ten1"),("Bostadsrätt","ten2"),("Äganderätt","ten3"),("Andrahandskontrakt","ten4")])
    roles = f'<figure class="specimen"><figcaption><h3>{t("roles")}</h3></figcaption><dl>{role_rows}</dl>{source_link("tenure")}</figure>'
    permissions = (f'<p>Subaffitto · {article_link("permissions")}</p>'
                   '<p><a href="#lavori">Verificare i permessi per i lavori →</a></p>'
                   '<h4 id="lavori">Lavori nell’appartamento</h4>'
                   + renovation(item))
    signs = [("Matavfall","food"),("Restavfall","residual"),("Förpackningar","packaging"),
             ("Återvinningscentral","centre")]
    sorting = "".join(f'<dt lang="sv">{word}</dt><dd>{t(meaning)}</dd>' for word,meaning in signs)
    building = building_plate(t)
    waste = f'<figure class="specimen"><figcaption><h3>{t("sorting")}</h3></figcaption>{building}<p>{t("building")}</p><dl>{sorting}</dl>{source_link("waste")}</figure>'
    receipt = f'<figure class="pant-receipt"><figcaption>{t("pantdemo")}</figcaption><p>{t("pantbranch")}</p><p>{t("panttotal")} <strong>XX SEK</strong></p></figure>'
    deposit = item("tip","pantreturn","pantcode") + receipt + item("practice","pantoptions","pantshop","pantexpress")
    neighbour_note = f'<figure class="specimen"><figcaption>{t("notetitle")}</figcaption><blockquote lang="sv">Hej grannar! Den 12 juni kl. 17–20 firar vi en födelsedag hemma. Det kan höras lite musik. Ursäkta om vi stör. Tack för förståelsen! [Namn]</blockquote><p>{t("notetrans")}</p></figure>'
    sections["home"] = [
        ("findhome", f'<p>{article_link("permissions")}</p>' + roles + glossary("roles", l) + item("tip","occupants","roomad") + item("rule","housingbias","housingdo")),
        ("lease", item("tip","depositterms") + item("rule","rentlaw","privatelaw") + item("rule","protect","tenancy")),
        ("permissions", permissions),
        ("handover", item("practice","custom") + item("tip","inspectflat")
         + '<p><a href="#washroom">Prenotare la lavanderia →</a> · '
           '<a href="#recycle">Trovare il locale rifiuti →</a></p>')]
    sections["quotidiana"] = [
        ("washroom", item("practice","laundry","wash")),
        ("recycle", f'<p>{article_link("recycle")}</p><p><a href="#returns">Recuperare il deposito sui vuoti →</a></p>' + item("practice","wastehome","chute") + waste),
        ("returns",deposit),
        ("neighbours",item("rule","noiserules","noisefest","noisebuild") + item("tip","noisetip") + neighbour_note)]
    sections["office"] = [
        ("officebreak",item("practice","fika","fika","officeculture")),
        ("workbalance",item("practice","workhours","workbalance") + item("tip","priorities")),
        ("appointments",item("tip","punctual") + item("tip","work"))]
    invites = item("tip","invite")
    if c == "it":
        invites += item("practice","cafecmp","fika")
    cues = item("tip","reserveit") if c == "it" else ""
    sections["social"] = [
        ("friends",invites), ("boundaries",cues + item("tip","space") + item("tip","privacy")),
        ("farmstand",item("practice","farmcustom","farmexample") + item("tip","farmpay") + f'<a href="#payments">Swish · {t("payments")}</a>'),
        ("outdoors",item("rule","outdooraccess","outdoorcode","outdoorcamp") + item("tip","outdoorplan","outdoorreserve","outdoorcode"))]
    if c == "it":
        sections["social"].insert(1, ("shoes",item("practice","shoescustom","shoes") + item("tip","shoestip")))
    if h == "family":
        sections["social"].append(("pramnaps",item("practice","pramcustom","pramsleep") + item("tip","pramcare","safesleep","pramcold")))
    merge = item("rule","merge","trafik")
    if c == "it":
        merge += item("tip","mergeit","aci","trafik")
    merge += merge_figure(t) + source_link("aci") + " · " + source_link("trafik")
    caption = t("cross")
    bars = "".join(f'<rect x="180" y="{y}" width="28" height="6" fill="#ffffff"/>' for y in range(25,79,11))
    parking_rules = item("rule","cross","trafik") + f'<figure><svg viewBox="0 0 340 90" role="img" aria-labelledby="cross-title cross-desc"><title id="cross-title">{caption.split("→")[0]}</title><desc id="cross-desc">{caption}</desc><rect x="8" y="22" width="324" height="62" fill="#5d6b70"/><rect x="62" y="25" width="118" height="54" fill="#8b3f25"/>{bars}<text x="93" y="59" style="fill:white">10 m</text><path d="M224 51h76m-8 -6 8 6 -8 6" stroke="white" fill="none" stroke-width="3"/></svg><figcaption>{caption}</figcaption></figure>' + item("rule","clean","sign","clean")
    sections["road"] = [
        ("prepare", item("rule","licence","licence") + item("rule","winter","winter","belt") + item("tip","visibility","fog")),
        ("driving", item("rule","priority","priority") + item("rule","speed","speed")),
        ("enter", merge), ("parked", f'<p>{article_link("notices")}</p>' + item("tip","park","park") + parking_rules),
        ("notices", notices)]
    return sections


@lru_cache(maxsize=1)
def fragments():
    """Build the reference articles from the same passages as the full manual."""
    sections = sections_for("it", "family", "choose", "it")
    t, item = editorial("it")
    parts = {k: body for group in sections.values() if isinstance(group, list) for k, body in group}
    parts["departure"] = sections["departure"]
    parts["rights"] = sections["rights"] + "".join(
        f'<details class="status"><summary>{t(s)}</summary>{residence(s, item)}</details>'
        for s in STATUS[1:])
    parts["solo"] = item("tip", "solotask")
    parts["couple"] = item("tip", "coupletask")
    parts["checklist"] = "Prepara il trasferimento da solo, in coppia o in famiglia con figli."
    parts.update(family_topics(item))
    parts["lavori"] = renovation(item)
    parts["rifiuti"] = parts["recycle"]
    parts.update({key: article_content(key, t, item, source_link) for key in ARTICLES})
    return parts


@lru_cache(maxsize=1)
def topics():
    return catalogue(COPY, fragments())


def article_body(key):
    # Reuse the printed manual's cross-references, including the old waste-room ID.
    def local(match):
        other = match[1]
        if other == "recycle":
            other = "rifiuti"
        if other not in PAGES:
            return match[0]
        return f'href="{PAGES[other][0]}"'
    body = re.sub(r'href="(?:guida\.html)?#([a-z]+)"', local, fragments()[key])
    return chapter(body, key, "it")


def share_link(path, label):
    mail = "mailto:?subject=" + quote(label) + "&amp;body=" + quote(public(path), safe="")
    return f'<a class="share" href="{mail}">{icon("action")}Condividi via email</a>'


def page(c, h, s, l, *, neutral=False):
    t, item = editorial(l)
    sections = sections_for(c, h, s, l)
    def choices(key, values, selected):
        links = []
        for value in values:
            target = filename(c,value,s,l) if key=="house" else filename(c,h,value,l)
            label = t(value)
            suffix = "#tasks" if key == "house" else "#rights"
            links.append(f'<span aria-current="true">{label}</span>' if value==selected else f'<a href="{target}{suffix}">{label}</a>')
        return f'<p><strong>{t(key)}</strong></p><ul class="route-options">'+''.join(f'<li>{link}</li>' for link in links)+'</ul>'

    title, description = LANDINGS[c,l]
    headings = {"home": "Casa e affitti", "quotidiana": "Vita quotidiana", "deadlines": "Tasse, fatture e debiti"}
    school_notes = ('<h3 id="scuola">Scuola e prescuola</h3>' + "".join(family_topics(item).values()))
    if neutral:
        name = "guida.html"
        label = "Guida per argomento"
        headings["tasks"] = "Scuola e famiglia"
        profile = ""
        sections["rights"] = fragments()["rights"]
        sections["tasks"] = school_notes
    else:
        name = filename(c,h,s,l)
        label = f"{COPY[h][l]} · {COPY[s][l]}"
        profile = (f'<details class="settings"><summary>{t("edit")}</summary><div id="profilo">'
                   + choices("house", HOUSE, h) + choices("status", STATUS, s) + '</div></details>')
        sections["rights"] += '<p><a href="#profilo">Cambia cittadinanza o status ↑</a></p><p><a href="#tasks">Torna alla checklist ↑</a></p>'
        notes = school_notes if h == "family" else fragments()[h]
        sections["tasks"] = (f'<div class="profile"><strong>{t(h)} · {t(s)}</strong>{profile}</div>'
                             '<p class="note">Spunta solo le azioni che ti riguardano. La freccia apre le istruzioni.</p>'
                             '<div class="progress-tools"><span id="saved" role="status"></span>'
                             '<button type="button" id="reset" hidden>Azzera spunte</button></div>'
                             + checklist(topics(), h) + '<h3>Note per la partenza</h3>' + notes)
        sections = {"tasks": sections.pop("tasks"), **sections}

    for key, sub in [("departure","before"),("rights","basis"),("tasks","checklist")]:
        sections[key] = [(sub,sections[key])]
    content = ""
    for n,(key,groups) in enumerate(sections.items(),1):
        blocks = ""
        if key == "home":
            blocks = '<p><a href="#quotidiana">Lavanderia, rifiuti, vuoti e vicini →</a></p>'
        elif key == "deadlines":
            blocks = f'<p>{article_link("notices")}</p>'
        elif key == "social":
            blocks = f'<p><a href="#office">{t("office")} →</a></p>'
        for i,(sub,fragment) in enumerate(groups,1):
            if len(groups) == 1:
                blocks += f'<div class="single-topic" id="{sub}">{chapter(fragment,sub,l)}</div>'
                continue
            number = f"{n:02d}.{i}"
            block = chapter(fragment,sub,l).replace("<h3>","<h4>").replace("</h3>","</h4>")
            target = topics()["rifiuti" if sub == "recycle" else sub]
            permalink = f'<a class="permalink" href="{target["href"]}">Apri la scheda →</a>' if sub not in ("notices","permissions") else ""
            blocks += f'<div class="subchapter" id="{sub}"><h3><span>{number}</span> {t(sub)}</h3>{block}{permalink}</div>'
        heading = headings[key] if key in headings else t(key)
        content += f'<section id="{key}"><h2>{heading}</h2>{blocks}</section>'
    meta = metadata(f"{title} · {label}",description,name,l)
    intro = "Guida per argomento" if neutral else "Il tuo trasferimento"
    body = f"""<div class="guide-head"><h1>{intro}</h1></div>
<div class="layout"><aside class="toc"><details class="directory"><summary>Indice degli argomenti</summary>
{directory(topics())}</details></aside><div class="reading">{content}</div></div>"""
    footer = f'<p>{share_link(name, title)}</p>{t("review")} · <time datetime="2026-12-07">2026-12-07</time><p>{t("notice")}</p>'
    return document(meta, body, footer, profile=not neutral)


def task_page(path, keys):
    first = topics()[keys[0]]
    group = first["group"]
    title = COLLECTIONS.get(path, first["title"])
    descriptions = {
        "notices": "Riconosci un avviso di parcheggio pubblico o privato in Svezia e controlla come pagare, contestare o verificare un sospetto falso.",
        "recycle": "Scopri dove conferire gli imballaggi domestici in Svezia e come individuare il punto di raccolta del tuo edificio.",
        "italiano": "Verifica i requisiti per le lezioni di italiano come lingua madre e a chi presentare la domanda nella scuola svedese.",
        "permissions": "Prima della cauzione verifica chi firma il contratto, il permesso di subaffitto e la sua durata.",
    }
    description = descriptions.get(keys[0], LANDINGS["it", "it"][1])
    meta = metadata(title + " · Italia → Svezia", description, path, "it")
    if len(keys) == 1:
        body = article_body(keys[0]).replace("<h3>", "<h2>").replace("</h3>", "</h2>")
    else:
        body = "".join(f'<section><h2 id="{k}">{escape(topics()[k]["title"])}</h2>'
                       f'{article_body(k)}</section>' for k in keys)
    # No repeated link to the same destination below an answer.
    linked = set(re.findall(r'href="([^"]+)"', body))
    related = "".join(f'<a href="{e["href"]}">{escape(e["title"])}</a>'
                      for k,e in topics().items() if e["group"] == group and k not in keys
                      and e["href"] not in linked)
    content = f"""<div class="article-layout"><div class="answer">
<a class="return-link" href="index.html#argomenti" hidden></a>
<p class="rubric"><a href="index.html#argomenti">Indice</a> / {group}</p>
<h1>{escape(title)}</h1>{body}
{share_link(path, title)}</div>
<aside class="related"><h2>{group}</h2>{related}<a class="back" href="index.html#argomenti">← Tutti gli argomenti</a></aside></div>"""
    return document(meta, content, COPY["frontnotice"]["it"])


def home_page(c, l, title, description):
    head = metadata(title,description,entrance(c,l),l,{})
    labels = {"solo":"Da solo o da sola","couple":"In coppia senza figli","family":"In famiglia con figli"}
    routes = "".join(f'<li><a href="{filename(c,h,"choose",l)}#tasks">{labels[h]} <span aria-hidden="true">→</span></a></li>' for h in HOUSE)
    body = f"""<div class="front">
<div class="cover"><div class="cover-copy"><p class="rubric">Manuale da campo</p>
<h1>Guida pratica alla <br>vita <em>in Svezia</em></h1>
<p class="deck">Dall’Italia alla Svezia, dai primi documenti alle piccole cose di ogni giorno.</p></div>
<div class="art">{MAP_WATERMARK}<img class="book" src="assets/copertina.webp" alt="" width="560" height="640"></div>
<div class="choices"><a href="#paths" aria-controls="paths">Mi sto trasferendo <span aria-hidden="true">↓</span></a>
<a href="#argomenti">Cerca un argomento <span aria-hidden="true">↓</span></a></div></div>
<section id="paths" tabindex="-1"><p class="rubric">Mi sto trasferendo</p><h2>Chi parte?</h2>
<p>Scegli la tua checklist. Puoi indicare la cittadinanza o lo status di soggiorno per ogni persona.</p>
<ul class="house-links">{routes}</ul></section>
<section id="argomenti" tabindex="-1"><h2>Indice della guida</h2>{directory(topics(), home=True)}</section></div>"""
    return document(head, body, COPY["frontnotice"][l], home=True)


def build():
    OUT.mkdir(exist_ok=True)
    links = []
    parked = f'<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Edizione sospesa · Guida pratica alla vita in Svezia</title>{HEAD_ASSETS}<main class="guide-head"><h1>Questa edizione è sospesa</h1><p>La guida attualmente disponibile è in italiano e riguarda chi parte dall’Italia.</p><a href="index.html">Apri la guida dall’Italia</a></main></html>'
    for c,l in ARCHIVED_LANDINGS:
        if (c,l) not in PUBLIC_EDITIONS:
            (OUT/entrance(c,l)).write_text(parked, encoding="utf-8")
        for h,s in product(HOUSE,STATUS):
            name = filename(c,h,s,l)
            if (c,l) not in PUBLIC_EDITIONS:
                (OUT/name).write_text(parked, encoding="utf-8")
                continue
            (OUT/name).write_text(page(c,h,s,l), encoding="utf-8")
            links.append(f'<li><a href="{name}">{COPY[h][l]} · {COPY[s][l]}</a></li>')
    (OUT/"routes.html").write_text(f'<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Percorsi disponibili</title><meta name="robots" content="noindex,follow">{HEAD_ASSETS}<main><h1>Percorsi disponibili</h1><ul>'+"".join(links)+'</ul></main></html>', encoding="utf-8")
    for (c,l),(title,description) in LANDINGS.items():
        (OUT/entrance(c,l)).write_text(home_page(c, l, title, description), encoding="utf-8")
    (OUT/"guida.html").write_text(page("it", "family", "choose", "it", neutral=True), encoding="utf-8")
    pages = {}
    for key, entry in topics().items():
        if key != "checklist":
            pages.setdefault(entry["href"].split("#")[0], []).append(key)
    for path, keys in pages.items():
        (OUT/path).write_text(task_page(path, keys), encoding="utf-8")
    (OUT/"indice.js").write_text(search_script(topics()), encoding="utf-8")
    for verification in (ROOT / "verification").glob("google*.html"):
        (OUT / verification.name).write_bytes(verification.read_bytes())
    discovery(OUT, INDEXABLE_PAGES)
    (OUT/"assets").mkdir(exist_ok=True)
    (OUT/CSS_PATH).write_bytes(CSS_BYTES)
    for name in ["style.css", "guide.js","search.js","assets/italia-svezia.svg","assets/guida-icona.svg","assets/guida-32.png","assets/guida-logo.png","assets/copertina.webp"]:
        (OUT/name).write_bytes((ROOT/name).read_bytes())

if __name__ == "__main__":
    build()
