"""One catalogue for HTML navigation, common tasks and the local search index."""
import json
import re
from html import escape, unescape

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


# A page can contain several short tasks. Each task has one index entry.
GROUPS = {
    "Trasferirsi": "checklist solo couple departure rights identity",
    "Documenti e servizi": "mobile payments mail",
    "Salute": "primarycare coverage",
    "Casa e affitti": "firstrent findhome permissions lease handover lavori",
    "Famiglia e scuola": "scuola italiano ritiro congedi allowances pramnaps",
    "Lavoro": "jobsearch offer payroll trader workbalance officebreak appointments",
    "Tasse, fatture e debiti": "filing settlement bills recovery",
    "Auto e parcheggi": "prepare driving enter parked notices",
    "Vita quotidiana": "washroom neighbours rifiuti recycle returns farmstand",
    "Incontri e tempo libero": "friends shoes boundaries outdoors",
}
# Topic ID, destination and optional override of a chapter heading.
PAGES = {
    "checklist": ("index.html#paths", "La mia checklist"),
    "solo": ("partire.html#solo", "Organizzarsi da soli"),
    "couple": ("partire.html#couple", "Organizzarsi in coppia"),
    "departure": ("aire.html", "Prima di partire e iscrizione all’AIRE"),
    "rights": ("soggiorno.html", "Verificare il diritto di soggiorno"),
    "identity": ("registrazione.html", "Registrare il trasferimento e ottenere il personnummer"),
    "mobile": ("telefono.html",),
    "payments": ("pagamenti.html", "BankID, Swish e pagamenti online"),
    "mail": ("posta.html",),
    "primarycare": ("medico.html", "Trovare un medico e sapere chi chiamare"),
    "coverage": ("copertura-sanitaria.html",),
    "findhome": ("cercare-casa.html", "Cercare casa e capire chi firma"),
    "lease": ("contratto.html", "Contratto, cauzione e preavviso"),
    "handover": ("consegna.html",),
    "lavori": ("lavori.html", "Permessi per i lavori in casa"),
    "scuola": ("scuola.html", "Iscrivere i figli a scuola o in prescuola"),
    "ritiro": ("ritiro.html", "Organizzare il ritiro e il ritorno da scuola"),
    "congedi": ("congedi.html", "Congedo parentale e indennità"),
    "allowances": ("prestazioni.html",),
    "pramnaps": ("sonno-all-aperto.html",),
    "payroll": ("busta-paga.html",),
    "trader": ("lavoro-autonomo.html",),
    "workbalance": ("ufficio.html#workbalance",),
    "officebreak": ("ufficio.html#officebreak",),
    "appointments": ("ufficio.html#appointments",),
    "filing": ("dichiarazione.html",),
    "settlement": ("conguaglio.html",),
    "bills": ("fatture.html",),
    "recovery": ("recupero-crediti.html",),
    "prepare": ("patente.html",),
    "driving": ("guida-stradale.html",),
    "enter": ("autostrada.html",),
    "parked": ("parcheggiare.html",),
    "washroom": ("palazzo.html#washroom",),
    "neighbours": ("palazzo.html#neighbours",),
    "rifiuti": ("rifiuti.html", "Separare i rifiuti domestici"),
    "returns": ("pant.html", "Pant · Restituire bottiglie e lattine"),
    "farmstand": ("acquisti.html",),
    "friends": ("incontri.html#friends",),
    "shoes": ("incontri.html#shoes",),
    "boundaries": ("incontri.html#boundaries",),
    "outdoors": ("natura.html",),
    **ARTICLES,
}
COLLECTIONS = {
    "partire.html": "Prepararsi alla partenza",
    "palazzo.html": "Vivere nel palazzo",
    "ufficio.html": "La vita in ufficio",
    "incontri.html": "Incontri e inviti",
}
QUESTIONS = {
    "notices": "Come contesto una multa?",
    "recycle": "Dove porto gli imballaggi?",
    "italiano": "Come chiedo l’italiano a scuola?",
    "permissions": "Chi mi affitta casa è autorizzato?",
}


def catalogue(copy, fragments):
    entries = {}
    for group, keys in GROUPS.items():
        for key in keys.split():
            path, *title = PAGES[key]
            text = re.sub(r"<[^>]*>", " ", fragments[key])
            entries[key] = dict(id=key, title=title[0] if title else copy[key]["it"],
                                group=group, href=path, text=" ".join(unescape(text).split()))
    return entries


def search_script(entries):
    data = json.dumps(list(entries.values()), ensure_ascii=False, separators=(",", ":"))
    return ("const guideIndex=" + data + ";\n"
            "if(typeof module!=='undefined') module.exports=guideIndex;\n")


def search_field():
    return f"""<div class="lookup" hidden><label class="sr" for="lookup">Cerca nella guida</label>
<div>{symbol("search")}<input id="lookup" type="search" placeholder="Es. affitto, scuola, pant" autocomplete="off" enterkeyhint="search"><button type="button" hidden>Azzera</button></div>
<p role="status" aria-live="polite"></p></div><div class="results" hidden></div>"""


def directory(entries, home=False):
    def link(key):
        entry = entries[key]
        resume = ' class="resume"' if key == "checklist" else ""
        return f'<a{resume} href="{entry["href"]}">{escape(entry["title"])}</a>'

    links = []
    for group, keys in GROUPS.items():
        topics = "".join(link(k) for k in keys.split())
        links.append(f'<details><summary>{escape(group)}</summary>{topics}</details>')
    quick = ""
    if home:
        questions = "".join(f'<a href="{entries[k]["href"]}">{symbol(k)}{escape(q)}</a>' for k, q in QUESTIONS.items())
        quick = f'<div class="quick"><h3>Risposte pratiche</h3>{questions}</div>'
    return f"""<nav aria-label="Indice della guida">
{search_field() if home else ""}
<div class="topics">{quick}<div class="groups">{"".join(links)}</div></div></nav>"""
