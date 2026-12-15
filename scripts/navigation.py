"""One catalogue for HTML navigation, common tasks and the local search index."""
import json
import re
from html import escape, unescape
from itertools import chain

from articles import ARTICLES

SYMBOLS = {
    "notices": "M5 2h14v20l-3.5-2-3.5 2-3.5-2L5 22z M9 7h6M9 11h6M9 15h3",
    "recycle": "M2 7l10-5 10 5v10l-10 5-10-5z M2 7l10 5 10-5M12 12v10M7 4.5l10 5",
    "italiano": "M12 6C9 4 5 4 2 4v15c3 0 7 0 10 2 3-2 7-2 10-2V4c-3 0-7 0-10 2v15",
    "permissions": "M2 11l10-9 10 9 M5 9v12h14V9M10 21v-8h4v8",
    "search": "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0zM15 15l6 6",
    "index": "M3 5h1M8 5h13M3 12h1M8 12h13M3 19h1M8 19h13",
    "check": "M9 4H5v18h14V4h-4M9 2h6v4H9zM8 13l3 3 5-6",
}


def symbol(key):
    return (f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="{SYMBOLS[key]}"/></svg>')


GROUPS = {
    "Documenti e servizi": "departure rights identity mobile payments mail coverage primarycare",
    "Casa e affitti": "findhome permissions lease handover lavori",
    "Famiglia e scuola": "scuola italiano allowances pramnaps",
    "Lavoro e denaro": "payroll filing settlement trader bills recovery officebreak workbalance appointments",
    "Auto e parcheggi": "prepare driving enter parked notices",
    "Vita quotidiana": "washroom rifiuti recycle returns neighbours farmstand",
    "Incontri e tempo libero": "friends shoes boundaries outdoors",
}
TITLES = {
    "departure": "Prima di partire e iscrizione all’AIRE",
    "scuola": "Scuola, prescuola e congedi",
    "lavori": "Permessi per i lavori in casa",
    "findhome": "Cercare casa e capire chi firma",
    "lease": "Contratto, cauzione e preavviso",
    "rifiuti": "Separare i rifiuti domestici",
    "returns": "Pant · Restituire bottiglie e lattine",
    "payments": "BankID, Swish e pagamenti online",
}
QUESTIONS = {
    "notices": "Come contesto una multa?",
    "recycle": "Dove porto gli imballaggi?",
    "italiano": "Come chiedo l’italiano a scuola?",
    "permissions": "Chi mi affitta casa è autorizzato?",
}
STAGES = {
    "Prima di partire": ("rights", "departure", "coverage"),
    "Prima di firmare": ("permissions", "lease"),
    "All’arrivo": ("handover", "identity", "mobile", "payments", "mail"),
}


def catalogue(copy, sections, bodies):
    # The full reference guide includes all household topics.
    fragments = dict(chain.from_iterable(v for v in sections.values() if isinstance(v, list)))
    fragments.update({k: v for k, v in sections.items() if isinstance(v, str)})
    fragments["scuola"] = fragments["tasks"]
    fragments["rifiuti"] = fragments["recycle"]
    fragments["lavori"] = fragments["permissions"]
    fragments.update(bodies)
    entries = {}
    for group, keys in GROUPS.items():
        for key in keys.split():
            if key in ARTICLES:
                href, title = ARTICLES[key]
            else:
                href = "guida.html#" + ("recycle" if key == "rifiuti" else key)
                title = TITLES[key] if key in TITLES else copy[key]["it"]
            text = re.sub(r"<[^>]*>", " ", fragments[key])
            entries[key] = dict(id=key, title=title, group=group, href=href,
                                text=" ".join(unescape(text).split()))
    return entries


def destination(entry, household=None):
    href = entry["href"]
    if household and href.startswith("guida.html#"):
        if household == "family" or entry["id"] not in {"scuola", "pramnaps"}:
            return href.removeprefix("guida.html")
    return href


def directory(entries, household=None, home=False):
    links = []
    for group, keys in GROUPS.items():
        topics = "".join(f'<a href="{destination(entries[k], household)}">{escape(entries[k]["title"])}</a>'
                         for k in keys.split())
        links.append(f'<details><summary>{escape(group)}</summary>{topics}</details>')
    data = [dict(e, href=destination(e, household)) for e in entries.values()]
    index = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    quick = ""
    if home:
        questions = "".join(f'<a href="{entries[k]["href"]}">{symbol(k)}{escape(q)}</a>' for k, q in QUESTIONS.items())
        quick = f'<div class="quick"><h3>Risposte pratiche</h3>{questions}</div>'
    return f"""<nav aria-label="Indice della guida">
<div class="lookup" hidden><label class="sr" for="lookup">Cerca nella guida</label>
<div>{symbol("search")}<input id="lookup" type="search" placeholder="Es. affitto, scuola, pant" autocomplete="off" enterkeyhint="search"><button type="button" hidden>Azzera</button></div>
<p role="status" aria-live="polite"></p></div><div class="results" hidden></div>
<div class="topics">{quick}<div class="groups">{"".join(links)}</div></div></nav>
<script type="application/json" id="search-index">{index}</script>"""


def itinerary(entries, household):
    parts = []
    for stage, keys in STAGES.items():
        tasks = "".join(f'<div class="step"><input type="checkbox" aria-label="{escape(entries[k]["title"])}">'
                        f'<a href="{destination(entries[k], household)}">{escape(entries[k]["title"])}</a></div>'
                        for k in keys)
        parts.append(f'<h3>{stage}</h3>{tasks}')
    return "".join(parts)
