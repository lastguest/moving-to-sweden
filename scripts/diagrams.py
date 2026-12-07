"""Inline, scalable educational figures with a text equivalent."""
from html import escape

def admin_figure(lang):
    title, steps, legend = {
        "it": ("Dall’arrivo a BankID", ["Verifica del diritto di soggiorno","Registrazione · Skatteverket","Identificazione · banca emittente"], "Ogni passaggio ha requisiti propri. Dopo la prima iscrizione anagrafica, usa il personnummer per chiedere BankID alla banca."),
        "en": ("From arrival to BankID", ["Check residence rights","Population registration · Skatteverket","Identification · issuing bank"], "Each step has its own requirements. After first registration, use your personnummer to request BankID from the bank."),
        "es": ("De la llegada a BankID", ["Comprobar el derecho de residencia","Registro · Skatteverket","Identificación · banco emisor"], "Cada paso tiene sus requisitos. Tras la primera inscripción usa el personnummer para solicitar BankID al banco."),
        "fr": ("De l’arrivée à BankID", ["Vérifier le droit au séjour","Inscription · Skatteverket","Identification · banque émettrice"], "Chaque étape a ses conditions. Après la première inscription, utilisez votre personnummer pour demander BankID à la banque."),
        "de": ("Von der Ankunft zur BankID", ["Aufenthaltsrecht klären","Anmeldung · Skatteverket","Identitätsprüfung · ausstellende Bank"], "Jeder Schritt hat eigene Voraussetzungen. Nach der ersten Anmeldung mit der Personennummer BankID bei der Bank beantragen.")
    }[lang]
    nodes = "".join(f'<circle cx="18" cy="{22+i*32}" r="6" fill="#19565a"/><text x="34" y="{27+i*32}">{escape(step)}</text>' for i,step in enumerate(steps))
    description = ". ".join(steps) + ". " + legend
    return f'<figure><svg viewBox="0 0 360 108" role="img" aria-labelledby="admin-title admin-desc"><title id="admin-title">{title}</title><desc id="admin-desc">{description}</desc><path d="M18 22v64" stroke="#19565a"/>{nodes}</svg><figcaption>{legend}</figcaption></figure>'

def building_plate(t):
    """Section through a stairwell and detached sorting shed; markers key the legend."""
    flights = "".join(
        f'<g transform="translate(0 {y})"><path d="M30 0h12v-6h11v-6h11v-6h11v-6h11v-6h21v5H90L45 6H30z" fill="#d4d6c7"/><path d="M39 -6v-19l49-28h18m-46 39v-23m21 11v-23" fill="none" stroke-width="1"/></g>'
        for y in (103,150))
    bins = "".join(f'<g transform="translate({x} 134)"><path d="M0 0h20l-2 23H3z" fill="{color}"/><path d="M-2 -2h24v4H-2zM5 -4h9"/><circle cx="5" cy="25" r="2"/><circle cx="16" cy="25" r="2"/></g>' for x,color in [(255,"#d8c49c"),(280,"#bfcdbc"),(305,"#c7cfcb")])
    return f'''<svg class="plate" viewBox="0 0 360 194" role="img" aria-labelledby="building-title building-desc">
<title id="building-title">{t("building")}</title><desc id="building-desc">{t("wastehome")}</desc>
<defs><pattern id="floor-hatch" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 5l5-5" stroke="#9c9f8f" stroke-width="1"/></pattern></defs>
<g stroke="#33493e" stroke-width="1.2" stroke-linejoin="round" fill="none">
<path d="M10 163h340v7H10z" fill="url(#floor-hatch)"/><path d="M23 161V39l65-19 58 16v125" fill="#edece0"/>
<path d="M18 40l69-23 64 17-2 5-62-17-68 22z" fill="#afb9a9"/>
<path d="M26 60h85v5H26zm0 47h85v5H26z" fill="url(#floor-hatch)"/>
{flights}<path d="M120 45h10v103l-10 12h-14v-7h9l5-8z" fill="#b3c1b3"/>
<path d="M111 76l12 4v9l-12-4zm0 47l12 4v9l-12-4z" fill="#bd9458"/>
<path d="M238 162v-50l42-20 61 15v55" fill="#e8eadf"/>
<path d="M231 114l48-25 68 16-1 5-66-15-47 24z" fill="#b8c4b8"/>
<path d="M245 161v-39h85v39m-87-39h89" />{bins}
<path d="M118 79l38-22h26m123 84l16-58h18" stroke="#866332"/>
</g><g fill="#304d40"><circle cx="187" cy="57" r="9"/><circle cx="340" cy="81" r="9"/></g>
<g style="font:600 10px system-ui;text-anchor:middle"><text x="187" y="61" style="fill:white;font:inherit">1</text><text x="340" y="85" style="fill:white;font:inherit">2</text></g></svg>
<ol class="plate-key"><li>{t("inlet")}</li><li>{t("room")}</li></ol>'''

def payment_plate(t, parking=False):
    """Numbered non-payable specimen, with the real Swedish field names as text."""
    fields = ([("Betalningsmottagare","Transportstyrelsen"),("Bankgiro","XXX–XXXX"),
               ("OCR","XXXX XXXX"),("Belopp","XXX SEK"),("Förfallodatum","20XX–MM–DD")]
              if parking else [("Betalningsmottagare",t("fiction")),("Belopp","240 SEK"),
                               ("Förfallodatum","20XX–MM–DD"),("Bankgiro","XXX–XXXX"),
                               ("OCR / referensnummer","XXXX XXXX")])
    rows = []
    for index,(name,value) in enumerate(fields,1):
        y = 57 + (index-1)*24
        rows.append(f'<path d="M32 {y+7}h230" stroke="#b6b9a9" stroke-width=".6"/><text x="33" y="{y}" style="font:10px system-ui">{name}</text><text x="258" y="{y}" text-anchor="end" style="font:600 10px system-ui">{value}</text><path d="M267 {y-3}h24" stroke="#897343"/><circle cx="300" cy="{y-3}" r="7.5" fill="#314d40"/><text x="300" y="{y}" text-anchor="middle" style="font:600 9px system-ui;fill:white">{index}</text>')
    name = "Parkeringsanmärkning" if parking else "Faktura"
    return f'<svg class="plate" viewBox="0 0 328 178" role="img" aria-label="{t("parkpay" if parking else "facsimile")}"><path d="M17 5h242l17 17v148H17z" fill="#fffdf5" stroke="#74816e"/><path d="M259 5v17h17" fill="#e3e4d6" stroke="#74816e"/><text x="32" y="31" style="font:600 17px Georgia">{name}</text><path d="M32 38h226" stroke="#526451"/>{"".join(rows)}</svg>'

def parking_slip(t):
    """Two views of an illustrative slip; every payment field is deliberately void."""
    fields = [(65,"Parkeringsanmärkning"),(103,"Utfärdare: XXXXX"),(146,"Belopp: XXX SEK"),
              (168,"Bankgiro: XXX–XXXX"),(190,"OCR: XXXX XXXX"),(212,"Förfallodatum: XX–XX")]
    lines = ''.join(f'<text lang="sv" x="28" y="{y}">{word}</text>' for y,word in fields)
    pointers = ''.join(f'<path d="M188 {y}h20"/><circle cx="218" cy="{y}" r="9"/><text x="218" y="{y+4}" text-anchor="middle">{i}</text>'
                       for i,y in enumerate((61,100,164),1))
    return f'''<svg class="parking-slip" viewBox="0 0 340 305" role="img" aria-labelledby="slip-title slip-desc"><title id="slip-title">{t("slipwarning")}</title><desc id="slip-desc">{t("slipnote")}</desc>
    <path fill="#eac94b" stroke="#75683c" d="M231 34l86 4-11 238-85-4z"/>
    <path fill="#fffdf5" stroke="#69665b" d="M17 19h171v253l-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-5-4-6 4-8-4z"/>
    <g font-family="monospace" style="font-size:11px"><text x="28" y="43">{t("slipwarning")}</text>{lines}</g>
    <path d="M28 77h145M28 126h145M28 228h145" stroke="#817d71" stroke-dasharray="3 2"/>
    <g class="slip-pointers">{pointers}</g></svg><p>{t("slipnote")}</p>'''
