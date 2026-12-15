"""Build pre-rendered guides with only the Python standard library."""
from pathlib import Path
from hashlib import sha256
from html import escape
from itertools import product
from lexicon import annotate
from terms import PASSAGES, icon
from seo import entrance, metadata, discovery, public
from urllib.parse import quote
from merge import merge_figure
from diagrams import parking_slip, admin_figure, building_plate, payment_plate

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
    lines = (ROOT / "data" / (name + ".tsv")).read_text().splitlines()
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

def masthead(c,l,*profile):
    return f'<header class="mast"><a class="brand" href="{entrance(c,l)}"><img src="assets/guida-logo.png" alt="" width="34" height="40">{COPY["title"][l]}</a></header>'

def page(c, h, s, l):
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


    sections = {}
    sections["departure"] = item("tip", c+"note", c)
    rights = {"choose": ("pending", []), "eu": ("eutext", ["eu"]), "ch": ("chtext", ["ch"]), "other": ("othertext", ["other","card"]), "uk": ("uktext", ["uk","card"]), "wa": ("watext", ["uk"]), "nordic": ("nordictext", ["register"])}
    msg, refs = rights[s]
    sections["rights"] = item("rule" if refs else "tip", msg, *refs)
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
        ("identity", admin_figure(l) + item("rule","register","register","coord") + item("practice","queue")),
        ("mobile", item("tip","sim","prepaid") + item("tip","keepnumber","port","bank")),
        ("payments", item("tip","bank","bank") + item("tip","swish","swish") + swish_example),
        ("coverage", item("tip","health","health")),
        ("primarycare", item("tip","primarychoice","carecontact") + item("rule","primaryphone","careline") + item("tip","primarycost","carecost") + '<p><a class="action" href="https://www.1177.se/hitta-vard/">' + icon("action") + 'Cerca un centro sanitario</a> · Fonti verificate l’8 dicembre 2026</p>'),
        ("allowances",item("rule","benefits","benefits")),
        ("mail", item("tip","digital","mailbox","kivra","myndpost"))]
    stages = "".join(f"<li>{stage}</li>" for stage in t("flow").split(" → "))
    invoice_fields = [("Betalningsmottagare","payee",t("fiction")),("Belopp","amount","240 SEK"),
                      ("Förfallodatum","date","20XX–MM–DD"),("Bankgiro","recipient","XXX–XXXX"),
                      ("OCR / referensnummer","reference","XXXX XXXX")]
    invoice_rows = "".join(f'<dt lang="sv">{sw}</dt><dd><strong>{value}</strong><span>{t(label)}</span></dd>' for sw,label,value in invoice_fields)
    example = f'<figure class="specimen"><figcaption><b>{t("sample")}</b><h3>{t("facsimile")}</h3></figcaption>{payment_plate(t)}<dl class="key-fields">{invoice_rows}</dl>{source_link("invoice")} · {source_link("giro")}</figure>'
    parking = f'<figure class="specimen"><figcaption><b>{t("sample")}</b><h3>{t("parkingdemo")}</h3></figcaption>{parking_slip(t)}<dl><dt lang="sv">Parkeringsanmärkning</dt><dd>{t("publicnotice")}</dd><dt lang="sv">Kontrollavgift</dt><dd>{t("privatenotice")}</dd></dl>{source_link("privatepark")} · {source_link("slipmalmo")}</figure>'
    parking_rows = "".join(f'<dt lang="sv">{sw}</dt><dd><strong>{value}</strong><span>{t(label)}</span></dd>' for sw,label,value in [
        ("Betalningsmottagare","payee","Transportstyrelsen"),("Bankgiro","recipient","XXX–XXXX"),
        ("OCR","reference","XXXX XXXX"),("Belopp","amount","XXX SEK"),("Förfallodatum","date","20XX–MM–DD")])
    parking += f'<figure class="specimen"><figcaption><b>{t("sample")}</b><h3>{t("parkpay")}</h3></figcaption>{payment_plate(t, parking=True)}<dl class="key-fields">{parking_rows}</dl><p>{t("paysteps")}</p>{source_link("paypark")} · {source_link("polispark")}</figure>'
    notices = item("rule","paypark","paypark","privatepark","penal") + item("tip","parkfraud","parkfraud","paypark") + parking
    if c == "it":
        notices += item("rule","appealit","art203","art204","polispark")
    sections["deadlines"] = [
        ("payroll", item("rule","withheld","payrolltax")),
        ("filing", item("rule","threshold","filinglimit","skv434","who") + item("tip","prefilled","filetax","fromabroad") + item("rule","calendarcycle","dates26","datesnow") + item("rule","filetax","late","correct")),
        ("settlement", item("rule","finalbill","taxrefund","dates26") + item("tip","taxexample")),
        ("trader", item("rule","businessprepay","soletrader")),
        ("notices", notices),
        ("bills", item("tip","inboxdue","mailbox") + item("tip","bill","bill") + example),
        ("recovery", f'<ol class="timeline">{stages}</ol>' + item("rule","record","record"))]
    role_rows = "".join(f'<dt lang="sv">{name}</dt><dd>{t(key)}</dd>' for name,key in [
        ("Hyresrätt","ten1"),("Bostadsrätt","ten2"),("Äganderätt","ten3"),("Andrahandskontrakt","ten4")])
    roles = f'<figure class="specimen"><figcaption><h3>{t("roles")}</h3></figcaption><dl>{role_rows}</dl>{source_link("tenure")}</figure>'
    permissions = item("rule","rentapproval","brflaw","tenure")
    if c == "it":
        permissions += item("rule","rentitaly","italyrent")
    signs = [("Matavfall","food"),("Restavfall","residual"),("Förpackningar","packaging"),
             ("Återvinningscentral","centre")]
    sorting = "".join(f'<dt lang="sv">{word}</dt><dd>{t(meaning)}</dd>' for word,meaning in signs)
    building = building_plate(t)
    waste = f'<figure class="specimen"><figcaption><h3>{t("sorting")}</h3></figcaption>{building}<p>{t("building")}</p><dl>{sorting}</dl>{source_link("waste")}</figure>'
    receipt = f'<figure class="pant-receipt"><figcaption>{t("pantdemo")}</figcaption><p>{t("pantbranch")}</p><p>{t("panttotal")} <strong>XX SEK</strong></p></figure>'
    deposit = item("tip","pantreturn","pantcode") + receipt + item("practice","pantoptions","pantshop","pantexpress")
    neighbour_note = f'<figure class="specimen"><figcaption>{t("notetitle")}</figcaption><blockquote lang="sv">Hej grannar! Den 12 juni kl. 17–20 firar vi en födelsedag hemma. Det kan höras lite musik. Ursäkta om vi stör. Tack för förståelsen! [Namn]</blockquote><p>{t("notetrans")}</p></figure>'
    sections["home"] = [
        ("findhome", roles + item("tip","brfcontact","brflaw","brfhost") + f'<a href="#permissions">{t("permissions") } →</a>' + item("tip","rent") + item("tip","occupants","roomad") + item("rule","housingbias","housingdo")),
        ("lease", item("rule","rentlaw","privatelaw") + item("rule","protect","tenancy")),
        ("permissions", permissions),
        ("handover",item("practice","custom")),
        ("washroom", item("practice","laundry","wash")),
        ("recycle", item("practice","wastehome","chute") + item("rule","nearpack","packlaw","packinfo") + item("tip","findpack","packagreement") + waste),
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
        ("enter", merge), ("parked", item("tip","park","park") + parking_rules)]
    actions = [h+"task"]
    if h == "family":
        actions.extend(["leave", "child"])
    sections["tasks"] = "".join(f'<label class="task"><input type="checkbox"><span>{t(a)}</span></label>{glossary(a,l)}' for a in actions)
    if h == "family":
        sections["tasks"] += item("rule","italianclass","schoollang") + item("tip","askclass","schoolapplication")
        sections["tasks"] += " · ".join(source_link(k) for k in ["family","leave"])
    def choices(key,values,selected):
        links = []
        for value in values:
            target = filename(c,value,s,l) if key=="house" else filename(c,h,value,l)
            label = t(value)
            links.append(f'<span aria-current="true">{label}</span>' if value==selected else f'<a href="{target}">{label}</a>')
        return f'<p><strong>{t(key)}</strong></p><ul class="route-options">'+''.join(f'<li>{link}</li>' for link in links)+'</ul>'
    filters = choices("house",HOUSE,h) + choices("status",STATUS,s)

    for key,sub in [("departure","before"),("rights","basis"),("tasks","checklist")]:
        sections[key] = [(sub,sections[key])]
    nav, content = "", ""
    for n,(key,groups) in enumerate(sections.items(),1):
        entries, blocks = "", ""
        if key == "social":
            blocks = f'<p><a href="#office">{t("office")} →</a></p>'
        for i,(sub,fragment) in enumerate(groups,1):
            if len(groups) == 1:
                blocks += f'<div class="single-topic" id="{sub}">{chapter(fragment,sub,l)}</div>'
                continue
            number = f"{n:02d}.{i}"
            entries += f'<a href="#{sub}">{t(sub)}</a>'
            block = chapter(fragment,sub,l).replace("<h3>","<h4>").replace("</h3>","</h4>")
            blocks += f'<div class="subchapter" id="{sub}"><h3><span>{number}</span> {t(sub)}</h3>{block}</div>'
        if entries:
            nav += f'<details><summary>{t(key)}</summary>{entries}</details>'
        else:
            nav += f'<a class="chapter-link" href="#{key}">{t(key)}</a>'
        content += f'<section id="{key}"><h2>{t(key)}</h2>{blocks}</section>'
    title, description = LANDINGS[c,l]
    meta = metadata(f"{title} · {COPY[h][l]} · {COPY[s][l]}",description,filename(c,h,s,l),l)
    share_label = {"en":"Share this guide by email","it":"Condividi la guida via email","es":"Compartir la guía por correo","fr":"Partager le guide par courriel","de":"Leitfaden per E-Mail teilen"}[l]
    mail = "mailto:?subject=" + quote(title) + "&amp;body=" + quote(public(filename(c,h,s,l)),safe="")
    return f'''<!doctype html><html lang="{l}"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{meta}{HEAD_ASSETS}<script defer src="guide.js?v=3"></script>
{MAP_WATERMARK}<a class="skip" href="#guide">{t("skip")}</a>{masthead(c,l,h,s)}
<main><div class="guide-head"><div class="rubric">{t("edition")} / {t(c)}</div><h1>{t("title")}</h1><p class="profile">{t(h)} · {t(s)}</p></div><details class="settings"><summary>{t("edit")}</summary>{filters}</details>

<div class="layout" id="guide"><aside class="toc"><nav aria-label="Indice della guida"><div class="lookup" hidden><label for="lookup">Cerca nella guida</label><div><input id="lookup" type="search" autocomplete="off"><button type="button" hidden>Azzera</button></div><p role="status" aria-live="polite"></p></div><div class="results" hidden></div><div class="topics">{nav}</div></nav></aside><div class="reading">{content}</div></div></main><footer><p><a href="{mail}">{icon("action")}{share_label}</a></p>{t("review")} · <time datetime="2026-12-07">2026-12-07</time><p>{t("notice")}</p></footer></html>'''

def build():
    OUT.mkdir(exist_ok=True)
    links = []
    parked = f'<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Edizione sospesa · Guida pratica alla vita in Svezia</title>{HEAD_ASSETS}<main class="guide-head"><h1>Questa edizione è sospesa</h1><p>La guida attualmente disponibile è in italiano e riguarda chi parte dall’Italia.</p><a href="index.html">Apri la guida dall’Italia</a></main></html>'
    for c,l in ARCHIVED_LANDINGS:
        if (c,l) not in PUBLIC_EDITIONS:
            (OUT/entrance(c,l)).write_text(parked)
        for h,s in product(HOUSE,STATUS):
            name = filename(c,h,s,l)
            if (c,l) not in PUBLIC_EDITIONS:
                (OUT/name).write_text(parked)
                continue
            (OUT/name).write_text(page(c,h,s,l))
            links.append(f'<li><a href="{name}">{COPY[h][l]} · {COPY[s][l]}</a></li>')
    (OUT/"routes.html").write_text(f'<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Percorsi disponibili</title><meta name="robots" content="noindex,follow">{HEAD_ASSETS}<main><h1>Percorsi disponibili</h1><ul>'+"".join(links)+'</ul></main></html>')
    for (c,l),(title,description) in LANDINGS.items():
        path = entrance(c,l)
        head = metadata(title,description,path,l,{})
        def t(key):
            return escape(COPY[key][l])
        labels = {"solo":"Da solo o da sola","couple":"In coppia senza figli","family":"In famiglia con figli"}
        routes = "".join(f'<li><a href="{filename(c,h,"choose",l)}">{labels[h]} <span aria-hidden="true">→</span></a></li>' for h in HOUSE)
        (OUT/path).write_text(f'''<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{head}{HEAD_ASSETS}</head><body>{MAP_WATERMARK}<div class="front-sheet"><a class="skip" href="#paths">{t("skip")}</a><header class="mast"><span class="brand">Italia → Svezia</span></header><main class="front">

<div class="front-spread"><div class="front-title"><h1>{escape(title)}</h1><p class="front-subtitle">Per orientarsi, trasferirsi e vivere in Svezia, partendo dall’Italia.</p><p>{t("frontintro")}</p><p>{t("frontdetail")}</p></div>
<img class="front-cover" src="assets/copertina.webp" alt="Manuale verde con rosa dei venti e segnalibri italiano e svedese" width="560" height="640">
<section id="paths"><h2>Consulta la guida</h2><ul class="house-links">{routes}</ul></section></div>
</main></div><footer>{t("frontnotice")}</footer></body></html>''')
    for verification in (ROOT / "verification").glob("google*.html"):
        (OUT / verification.name).write_bytes(verification.read_bytes())
    discovery(OUT,[entrance(c,l) for c,l in LANDINGS])
    (OUT/"assets").mkdir(exist_ok=True)
    (OUT/CSS_PATH).write_bytes(CSS_BYTES)
    for name in ["style.css", "guide.js","assets/italia-svezia.svg","assets/guida-icona.svg","assets/guida-32.png","assets/guida-logo.png","assets/copertina.webp"]:
        (OUT/name).write_bytes((ROOT/name).read_bytes())

if __name__ == "__main__":
    build()
