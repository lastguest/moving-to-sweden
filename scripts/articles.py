"""Shared destinations and editorial content for the four public task pages."""
from html import escape
from diagrams import parking_slip, payment_plate
from terms import icon

ARTICLES = {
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
            f'<figure class="specimen"><figcaption><b>{t("sample")}</b>'
            f'<h3>{t("parkpay")}</h3></figcaption>{payment_plate(t, parking=True)}'
            f'<dl class="key-fields">{rows}</dl><p>{t("paysteps")}</p>'
            f'{source_link("paypark")} · {source_link("polispark")}</figure>')


def article_content(key, t, item, source_link):
    if key == "notices":
        return (
            '<p>Leggi il titolo dell’avviso. La procedura cambia in base a chi lo ha emesso.</p>'
            + item("rule", "paypark", "paypark", "polispark")
            + item("rule", "privatecharge", "privatepark")
            + item("rule", "penalty", "penal")
            + '<h2>Se sospetti un falso</h2>'
            + item("tip", "parkfraud", "parkfraud", "paypark")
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
            item("tip", "rent")
            + '<h2>Chi può autorizzare il subaffitto</h2>'
            + item("rule", "rentapproval", "brflaw", "tenure")
            + item("tip", "permittime")
            + item("tip", "brfcontact", "brflaw", "brfhost")
            + '<p><a href="guida.html#findhome">Riconoscere il tipo di alloggio →</a></p>'
            + '<h2>La differenza rispetto all’Italia</h2>'
            + item("rule", "rentitaly", "italyrent")
            + '<p><a href="guida.html#lease">Controllare il contratto e il preavviso →</a></p>'
            + '<p><a href="guida.html#lavori">Verificare i permessi per i lavori →</a></p>'
        )
    raise KeyError(key)
