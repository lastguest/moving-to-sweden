"""Terms are bound to editorial passages, independent of inflection or translation."""
PASSAGES = {
    # Keep glossary targets at their shared addresses after procedures move.
    "noticeguide": ("Belopp", "Förfallodatum", "Mottagare / betalningsmottagare",
                    "OCR / referensnummer", "SEK", "Transportstyrelsen / Polisen"),
    "roles": ("Förening",),
    "renovation": ("Hyresnämnden",),
    "wastehome": ("Bostadsrättsförening / BRF", "Fastighetsnära insamling"),
    "italianclass": ("Modersmålsundervisning",),
    "register": ("Samordningsnummer", "Personnummer", "Folkbokföring", "Skatteverket"),
    "bank": ("BankID", "Personnummer"),
    "health": ("Försäkringskassan", "1177 / vårdcentral", "EU-kort"),
    "swish": ("BankID",), "digital": ("Digital brevlåda","BankID","Personnummer"), "inboxdue": ("Digital brevlåda",),
    "tax": ("Skatteverket",),
    "filetax": ("Anstånd / omprövning", "Digital brevlåda"),
    "benefits": ("Försäkringskassan", "Föräldrapenning", "EU / EES", "SEK"),
    "itnote": ("AIRE",), "esnote": ("Registro de Matrícula Consular",),
    "frnote": ("Registre des Français établis hors de France",), "denote": ("Abmeldung",),
    "pending": ("EU / EES",), "eutext": ("EU / EES", "Uppehållsrätt"),
    "othertext": ("Uppehållstillstånd", "Uppehållskort", "EU / EES"),
    "uktext": ("Uppehållstillstånd", "Utträdesavtalet"),
    "chtext": ("Uppehållstillstånd",), "watext": ("Utträdesavtalet", "Uppehållsrätt"),
    "nordictext": ("Folkbokföring", "Skatteverket"),
    "familytask": ("Förskola", "Modersmålsundervisning"), "leave": ("Föräldrapenning","Försäkringskassan"),
    "paypark": ("Parkeringsanmärkning", "Kontrollavgift"),
    "appealit": ("Parkeringsanmärkning", "Transportstyrelsen / Polisen"),
    "bill": ("Kronofogden",), "record": ("Kronofogden", "Betalningsföreläggande", "Betalningsanmärkning"),
    "clean": ("Servicetid",), "coupletask": ("Uppehållskort",),
    "intro-it": ("AIRE","Personnummer","BankID"), "intro-fr": ("Personnummer",),
    "intro-es": ("Personnummer",), "intro-gb": ("Utträdesavtalet",), "intro-de": ("Abmeldung","Skatteverket"),
}

ICONS = {
    "reference": '<circle cx="10" cy="10" r="7.5"/><ellipse cx="10" cy="10" rx="3.4" ry="7.5"/><path d="M3 8h14M3 12h14"/>',
    "action": '<path d="M3 10h13m-5-5 5 5-5 5"/>',
}

def icon(kind):
    return f'<svg class="link-icon" aria-hidden="true" focusable="false" viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.45">{ICONS[kind]}</svg>'
