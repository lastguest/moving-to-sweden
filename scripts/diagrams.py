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
