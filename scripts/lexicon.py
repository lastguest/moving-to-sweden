"""Annotate text nodes of generated editorial fragments and collect chapter definitions."""
import re
from html import escape
from functools import lru_cache
from terms import PASSAGES

TITLE = dict(en="Glossary", it="Glossario", es="Glosario", fr="Glossaire", de="Glossar")
BRANDS = {"BankID", "1177", "SEK", "EU", "AIRE", "Abmeldung",
          "Registro de Matrícula Consular", "Registre des Français établis hors de France"}
ALIASES = {"coordination number":"Samordningsnummer","numero di coordinamento":"Samordningsnummer",
           "número de coordinación":"Samordningsnummer","numéro de coordination":"Samordningsnummer",
           "Koordinationsnummer":"Samordningsnummer","Personennummer":"Personnummer"}
SWEDISH = """tvättstuga soprum miljörum sopnedkast kontantkort förstahandskontrakt
bostadsrättsförening BRF hyresnämnden besittningsskydd fika hyresrätt bostadsrätt äganderätt
andrahandskontrakt matavfall restavfall förpackningar pant återvinningscentral mottagare belopp
betalningsmottagare förfallodatum referensnummer""".split()

@lru_cache
def matcher(terms):
    lookup = {alias.casefold(): term for term in terms for alias in [term,*term.split(" / ")]}
    lookup.update({k.casefold():v for k,v in ALIASES.items()})
    for word in [*SWEDISH,"inga barn","barnfritt","endast vuxna"]:
        lookup.setdefault(word.casefold(),None)
    return lookup, re.compile(r"(?<!\w)(?:"+"|".join(map(re.escape,sorted(lookup,key=len,reverse=True)))+r")(?!\w)",re.I)

def annotate(fragment, chapter, lang, definitions, source_link):
    lookup, pattern = matcher(tuple(definitions))
    used = {}
    def target(term):
        return f'{chapter}-def-{list(definitions).index(term)+1}'
    def mark(match):
        word = match.group()
        term = lookup[word.casefold()]
        foreign = word.casefold() not in {w.casefold() for w in (*BRANDS,*ALIASES)}
        label = f'<i lang="sv">{word}</i>' if foreign else word
        if term is None:
            return label
        used[term] = None
        return f'<a class="term-ref" href="#{target(term)}" aria-label="{escape(word,quote=True)} ({TITLE[lang]})">{label}<sup aria-hidden="true"> †</sup></a>'
    parts = re.split(r'(<[^>]+>)',fragment)
    blocked = None
    for n,part in enumerate(parts):
        if blocked:
            if part == f'</{blocked}>':
                blocked = None
        elif part.startswith('<!--terms:'):
            used.update(dict.fromkeys(PASSAGES.get(part[10:-3],())))
            parts[n] = ''
        elif re.match(r'<(a|svg|button)(?: |>)',part):
            blocked = re.match(r'<(\w+)',part)[1]
        elif not part.startswith('<'):
            parts[n] = pattern.sub(mark,part)
    if used:
        entries = []
        for term in sorted(used,key=str.casefold):
            source, meanings = definitions[term]
            label = escape(term)
            if term not in BRANDS:
                label = f'<i lang="sv">{label}</i>'
            entries.append(f'<dt tabindex="-1" id="{target(term)}">{label}</dt><dd>{escape(meanings[lang])} {source_link(source)}</dd>')
        parts.append(f'<div class="chapter-gloss"><h3>{TITLE[lang]}</h3><dl>{"".join(entries)}</dl></div>')
    return ''.join(parts)
