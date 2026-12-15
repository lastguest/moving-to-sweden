"""Use stable task IDs across all routes, even when a stage changes order."""
from html import escape

from articles import article_link


# Task ID, topic, short action, optional household. Each task has one check mark.
STAGES = {
    "Prima di partire": (
        ("residence", "rights", "Verifica il diritto di soggiorno"),
        ("italy", "departure", "Verifica gli obblighi anagrafici in Italia"),
        ("insurance", "coverage", "Controlla la copertura sanitaria"),
        ("budget", "solo", "Calcola la spesa iniziale per l’affitto su un solo reddito", "solo"),
        ("partner-docs", "couple", "Prepara un fascicolo per ciascun partner", "couple"),
        ("relationship", "couple", "Se serve, verifica quali prove del legame familiare presentare", "couple"),
        ("school-contact", "scuola", "Comunica al comune l’età dei figli e la data di arrivo", "family"),
        ("school-reports", "scuola", "Prepara le pagelle", "family"),
        ("guardianship", "scuola", "Raccogli i documenti sulla responsabilità genitoriale", "family"),
        ("school-place", "scuola", "Chiedi al comune un posto a scuola per i figli in età scolare", "family"),
        ("preschool", "scuola", "Per i più piccoli, chiedi come fare domanda per la prescuola", "family"),
        ("leave-dates", "congedi", "Se chiedi un congedo, concorda le date con il datore di lavoro", "family"),
        ("leave-pay", "congedi", "Chiedi una valutazione dell’indennità parentale", "family"),
    ),
    "Prima di firmare": (
        ("landlord", "permissions", "Verifica chi può affittarti la casa"),
        ("occupants", "findhome", "Chiedi quante persone possono abitare nella casa", "family"),
        ("lease-holders", "couple", "Chiarisci a chi intestare il contratto", "couple"),
        ("deposit", "lease", "Metti per iscritto le condizioni della cauzione"),
        ("notice", "lease", "Controlla il preavviso"),
        ("utilities", "lease", "Verifica quali utenze sono incluse"),
    ),
    "All’arrivo": (
        ("contact", "solo", "Salva il numero del locatore anche senza connessione", "solo"),
        ("directions", "solo", "Salva il tragitto per il primo appuntamento", "solo"),
        ("keys", "handover", "Ritira le chiavi"),
        ("damage", "handover", "Fotografa i danni già presenti"),
        ("bills", "couple", "Chiarisci a chi intestare le utenze", "couple"),
        ("registration", "identity", "Verifica come registrare il trasferimento"),
        ("id-check", "identity", "Se richiesto, prenota il controllo d’identità"),
        ("phone", "mobile", "Procurati un numero di telefono"),
    ),
    "Nelle prime settimane": (
        ("doctor", "primarycare", "Trova un centro sanitario vicino a casa"),
        ("bank", "payments", "Chiedi alla banca come ottenere l’identità elettronica"),
        ("mail", "mail", "Verifica come ricevere la posta ufficiale"),
        ("pickup", "ritiro", "Concorda con la scuola chi può ritirare tuo figlio", "family"),
        ("school-route", "ritiro", "Prima che torni da solo, prova il tragitto con tuo figlio", "family"),
        ("backup", "ritiro", "Scegli un contatto di riserva per il ritiro", "family"),
        ("italian", "italiano", "Chiedi alla scuola come richiedere l’italiano come lingua madre", "family"),
    ),
}


def checklist(entries, household):
    stages = []
    for title, tasks in STAGES.items():
        rows = []
        for task_id, topic, action, *profiles in tasks:
            if profiles and household not in profiles:
                continue
            href = "#rights" if topic == "rights" else entries[topic]["href"]
            label = escape(action)
            rows.append(
                f'<div class="step"><label><input type="checkbox" id="task-{task_id}" '
                f'data-task="{task_id}"><span>{label}</span></label>'
                f'<a href="{escape(href)}" aria-label="Istruzioni · {label}">'
                '<span aria-hidden="true">→</span></a></div>'
            )
        stages.append(
            f'<div class="stage"><h3>{title} <span class="progress" aria-live="polite"></span></h3>'
            f'{"".join(rows)}</div>'
        )
    return "".join(stages)


def family_topics(item):
    """Keep factual guidance in the existing TSV passages, outside the checklist."""
    return {
        "scuola": item("tip", "familytask", "family") + f'<p>{article_link("italiano")}</p>',
        "congedi": item("tip", "leave", "leave"),
        "ritiro": item("tip", "child"),
    }
