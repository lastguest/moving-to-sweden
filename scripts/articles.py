"""Shared destinations and editorial content for the four public task pages."""
from html import escape
from diagrams import parking_slip, payment_plate
from terms import icon

ARTICLES = {
    "firstrent": ("primo-affitto.html", "Trovare il primo affitto dall’Italia"),
    "jobsearch": ("cercare-lavoro.html", "Cercare lavoro dall’Italia con inglese e poco svedese"),
    "offer": ("valutare-offerta.html", "Valutare un’offerta prima di trasferirsi"),
    "notices": ("multa-parcheggio.html", "Contestare un avviso di parcheggio"),
    "recycle": ("imballaggi.html", "Dove portare gli imballaggi"),
    "italiano": ("italiano-a-scuola.html", "Chiedere l’italiano a scuola"),
    "permissions": ("verificare-locatore.html", "Verificare chi affitta casa"),
}


def article_link(key):
    path, title = ARTICLES[key]
    return f'<a class="action" href="{path}">{icon("action")}{escape(title)}</a>'


def parking_examples(t, source_link):
    fields = [
        ("Betalningsmottagare", "payee", "Transportstyrelsen"),
        ("Bankgiro", "recipient", "XXX–XXXX"),
        ("OCR", "reference", "XXXX XXXX"),
        ("Belopp", "amount", "XXX SEK"),
        ("Förfallodatum", "date", "20XX–MM–DD"),
    ]
    rows = "".join(f'<dt lang="sv">{sw}</dt><dd><strong>{value}</strong><span>{t(label)}</span></dd>'
                   for sw, label, value in fields)
    return (f'<figure class="specimen" id="esempio"><figcaption><b>{t("sample")}</b>'
            f'<h3>{t("parkingdemo")}</h3></figcaption>{parking_slip(t)}'
            f'<dl><dt lang="sv">Parkeringsanmärkning</dt><dd>{t("publicnotice")}</dd>'
            f'<dt lang="sv">Kontrollavgift</dt><dd>{t("privatenotice")}</dd></dl>'
            f'{source_link("privatepark")} · {source_link("slipmalmo")}</figure>'
            f'<figure class="specimen" id="pagamento"><figcaption><b>{t("sample")}</b>'
            f'<h3>{t("parkpay")}</h3></figcaption>{payment_plate(t, parking=True)}'
            f'<dl class="key-fields">{rows}</dl><p>{t("paysteps")}</p>'
            f'{source_link("paypark")} · {source_link("polispark")}</figure>')


def article_content(key, t, item, source_link):
    if key == "firstrent":
        return (
            '<h2>Scegli da dove cominciare</h2>'
            + item("tip", "rentstart", "rentpolice")
            + article_link("permissions")
            + '<h2>Stoccolma: leggere la coda</h2>'
            + item("practice", "rentqueue", "queuejoin", "queuefast", "queuechild")
            + '<h2>Affittare prima di avere BankID</h2>'
            + item("practice", "rentidentity", "homeqid", "qasasign", "samdeposit")
            + item("tip", "rentcash", "qasarefund", "samdeposit")
            + '<h2>Alle chiavi e alla riconsegna</h2>'
            + item("rule", "rentaddress", "jobworker")
            + item("tip", "rentkeys")
            + '<p><a href="registrazione.html">Registrare il trasferimento</a> · '
              '<a href="consegna.html">Documentare la consegna e le utenze</a></p>'
              '<small>Condizioni dei servizi consultate il 29 dicembre 2026.</small>'
        )
    if key == "jobsearch":
        return (
            '<h2>Leggi i requisiti prima di candidarti</h2>'
            + item("tip", "joblanguage", "jobportal")
            + '<p>Esempi illustrativi per due studi di architettura: «svedese, <i lang="sv">krav</i>» indica un requisito; '
              '«inglese richiesto, svedese <i lang="sv">meriterande</i>» indica che lo svedese è un titolo preferenziale. '
              'Chiedi a chi seleziona: in quale lingua si tengono le riunioni del team? E gli incontri con i clienti?</p>'
              '<h2>Controlla il diritto di lavorare</h2>'
            + item("rule", "jobright", "eu", "jobuhr")
            + '<h2>Prima di prenotare il viaggio</h2>'
            + item("tip", "jobtravel", "jobtms", "jobpartner", "jobduration")
            + '<h2>Hai un’offerta ma non il <i lang="sv">personnummer</i>?</h2>'
            + item("rule", "jobpay", "jobworker", "jobemployer")
            + '<blockquote lang="en">I’m an EU citizen and don’t require a Swedish work permit. My Swedish ID number is pending; could payroll confirm the interim procedure using Skatteverket’s employer guidance?</blockquote>'
              '<p><a href="registrazione.html">Registrare il trasferimento</a> · '
              '<a href="valutare-offerta.html">Valutare un’offerta prima di trasferirsi</a></p>'
        )
    if key == "offer":
        return (
            '<h2>Dal lordo al netto mensile</h2>'
            + item("tip", "offerincome", "netcalc")
            + '<h2>Quanto resta dopo le spese?</h2>'
            + item("tip", "offercost", "housecost")
            + '<ul><li><strong>Da solo.</strong> Netto ___ meno affitto, trasporti e spese ___ = margine ___ corone.</li>'
              '<li><strong>In coppia.</strong> Sommate i netti stimati separatamente. Ripetete il conto con un solo stipendio se il secondo lavoro è ancora da trovare.</li>'
              '<li><strong>Con figli.</strong> Aggiungete le spese per età e la retta comunale prevista. Inserite solo prestazioni già confermate.</li></ul>'
              '<h2>Quanto serve per partire?</h2>'
              '<p>Somma cauzione, viaggio, trasloco e alloggio temporaneo. Aggiungi il primo affitto se va pagato prima dello stipendio. '
              'Tieni questo fabbisogno iniziale separato dal margine mensile. Per confrontarti con l’Italia, dividi entrate e spese annue per dodici e converti entrambi i margini nella stessa valuta, annotando cambio e data.</p>'
              '<small>Fonti verificate il 22 dicembre 2026.</small>'
        )
    if key == "notices":
        return (
            '<nav class="decision" aria-labelledby="tipo-avviso">'
            '<p id="tipo-avviso">Che cosa leggi sul foglio?</p>'
            '<a href="#pubblico"><span><i lang="sv">Parkeringsanmärkning</i></span><small>Avviso pubblico</small></a>'
            '<a href="#privato"><span><i lang="sv">Kontrollavgift</i></span><small>Addebito privato</small></a>'
            '<a href="#esempio"><span>Non riconosco il documento</span><small>Guarda l’esempio</small></a>'
            '<a href="#falso"><span>Sospetto un falso</span></a>'
            '</nav>'
            '<h2 id="pubblico">Avviso pubblico</h2>'
            + item("rule", "paypark", "paypark", "polispark")
            + '<p><a href="#pagamento">Come leggere i dati per il pagamento →</a></p>'
            + '<h2 id="privato">Addebito privato</h2>'
            + item("rule", "privatecharge", "privatepark")
            + '<h2 id="falso">Se sospetti un falso</h2>'
            + item("tip", "parkfraud", "parkfraud", "paypark")
            + '<h2>Se hai ricevuto una sanzione penale</h2>'
            + item("rule", "penalty", "penal")
            + parking_examples(t, source_link)
            + '<h2>La differenza rispetto all’Italia</h2>'
            + item("rule", "appealit", "art203", "art204", "polispark")
            + '<p><a href="guida.html#parked">Controllare i cartelli prima di parcheggiare →</a></p>'
        )
    if key == "recycle":
        return (
            item("tip", "findpack", "packinfo")
            + '<p><a href="guida.html#returns">Bottiglie e lattine con il marchio '
              '<i lang="sv">pant</i>? Recuperare il deposito →</a></p>'
            + '<h2>Quali imballaggi raccoglie il comune</h2>'
            + item("rule", "nearpack", "packlaw", "packinfo")
            + item("practice", "localpack", "packagreement")
            + '<p><a href="guida.html#recycle">Leggere i cartelli del locale rifiuti →</a></p>'
        )
    if key == "italiano":
        return (
            item("tip", "askclass", "schoolapplication")
            + '<h2>Chi può fare domanda</h2>'
            + item("rule", "italianclass", "schoollang")
            + '<h2>Quando si attiva il corso</h2>'
            + item("rule", "classcourse", "schoollang")
            + '<p><a href="guida.html#scuola">Organizzare l’ingresso a scuola e in prescuola →</a></p>'
        )
    if key == "permissions":
        return (
            '<nav class="decision" aria-labelledby="chi-affitta">'
            '<p id="chi-affitta">Chi ti propone l’alloggio?</p>'
            '<a href="#inquilino"><span>L’inquilino principale</span></a>'
            '<a href="#cooperativa"><span>Un socio di una cooperativa</span></a>'
            '<a href="#identita"><span>Il proprietario</span></a>'
            '<a href="guida.html#findhome"><span>Non so chi firma</span><small>Riconosci il tipo di alloggio</small></a>'
            '</nav>'
            '<h2 id="identita">Prima di versare la cauzione</h2>'
            + item("tip", "rent")
            + '<h2 id="inquilino">Se affitta l’inquilino principale</h2>'
            + item("rule", "rentapproval", "tenure", "brfhost")
            + '<p><a href="#durata">Controllare la durata del permesso →</a></p>'
            + '<h2 id="cooperativa">Se affitta un socio della cooperativa</h2>'
            + item("rule", "brfapproval", "brflaw")
            + item("tip", "brfcontact", "brflaw", "brfhost")
            + '<h2 id="durata">Quanto dura il permesso?</h2>'
            + item("tip", "permittime")
            + '<h2>La differenza rispetto all’Italia</h2>'
            + item("rule", "rentitaly", "italyrent")
            + '<p><a href="guida.html#lease">Controllare il contratto e il preavviso →</a></p>'
            + '<p><a href="guida.html#lavori">Verificare i permessi per i lavori →</a></p>'
        )
    raise KeyError(key)
