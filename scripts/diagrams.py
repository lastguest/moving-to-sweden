"""Inline, scalable educational figures with a text equivalent."""
from html import escape

def merge_figure(language):
    labels = {
        "it": ("Entrare in autostrada", "Italia · Chi entra dà precedenza", "Svezia · Entrambi adeguano la velocità", "Blu continuo: chi è già in corsia. Arancio tratteggiato: chi entra. La doppia freccia mostra lo spazio da verificare, senza indicare una distanza minima. Esegui solo manovre sicure."),
        "en": ("Joining a motorway", "Italy · Entering traffic yields", "Sweden · Both drivers adjust speed", "Solid blue: motorway traffic. Dashed orange: joining traffic. The double arrow marks the gap to check, without prescribing a minimum distance. Only manoeuvre when safe."),
        "es": ("Entrada en autopista", "Italia · Quien entra cede", "Suecia · Ambos ajustan la velocidad", "Azul continuo: tráfico en la vía. Naranja discontinuo: incorporación. La flecha doble marca el hueco que comprobar, sin fijar distancia mínima. Maniobra solo si es seguro."),
        "fr": ("Insertion sur autoroute", "Italie · Le véhicule entrant cède", "Suède · Les deux adaptent leur vitesse", "Bleu continu : trafic sur autoroute. Orange pointillé : insertion. La double flèche indique l’espace à vérifier, sans fixer de distance minimale. Manœuvrez seulement en sécurité."),
        "de": ("Einfädeln auf der Autobahn", "Italien · Einfahrende gewähren Vorfahrt", "Schweden · Beide passen ihr Tempo an", "Blau durchgezogen: Autobahnverkehr. Orange gestrichelt: einfahrendes Fahrzeug. Der Doppelpfeil zeigt die zu prüfende Lücke, keinen Mindestabstand. Nur sichere Manöver ausführen.")
    }
    title, first, second, legend = labels[language]
    panels = []
    for i, caption in enumerate([first, second]):
        # The entering vehicle is behind the through car in A and fits in a gap in B.
        rear, front, join = (82, 240, 163) if i == 0 else (53, 280, 175)
        panels.append(f'<g transform="translate(0 {i*114})"><text x="10" y="19">{caption}</text><path d="M12 53 H345 M12 77 H64 Q94 77 115 65 H345" fill="none" stroke="#acb9b9"/><path d="M{rear-30} 58h24 M{front-30} 58h24" fill="none" stroke="#24618a" stroke-width="5" marker-end="url(#blue)"/><path d="M28 89 Q80 90 110 71 T{join} 61" fill="none" stroke="#994515" stroke-width="3" stroke-dasharray="5 3" marker-end="url(#orange)"/><path d="M{rear+15} 41 H{front-15} m-5 -3 5 3 -5 3 M{rear+20} 38 l-5 3 5 3" stroke="#37464b" fill="none"/></g>')
    return f'<figure><svg viewBox="0 0 360 219" role="img" aria-labelledby="merge-title merge-desc"><title id="merge-title">{title}</title><desc id="merge-desc">{first}. {second}. {legend}</desc><defs><marker id="blue" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="3" markerHeight="3" orient="auto"><path d="M0 0L8 4 0 8z" fill="#24618a"/></marker><marker id="orange" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L8 4 0 8z" fill="#994515"/></marker></defs>{"".join(panels)}</svg><figcaption>{legend}</figcaption></figure>'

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
