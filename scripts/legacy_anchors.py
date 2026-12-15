"""Public fragment identifiers from the rendered Italian guides at 901a8f3.

Keep the Swedish terms stable even if the order of the glossary source changes.
The Italian definitions and their sources remain in the editorial data.
"""

ANCHORS = set("""
admin-desc admin-title allowances appointments arrival basis before bills boundaries
building-desc building-title checklist coverage cross-desc cross-title deadlines
departure driving enter farmstand filing findhome floor-hatch friends guide handover home
identity lease lookup mail mobile motorway-merge neighbours notices office officebreak
outdoors parked payments payroll permissions prepare primarycare recovery recycle returns
rights road settlement shoes slip-desc slip-title social tasks trader washroom
workbalance
""".split())

# Each number identifies the term and the topics that defined it for every profile.
TERMS = {
    1: ("Samordningsnummer", "identity"),
    2: ("Personnummer", "identity mail mobile payments primarycare"),
    3: ("Folkbokföring", "identity"),
    4: ("Skatteverket", "filing identity payroll"),
    5: ("BankID", "identity mail mobile payments"),
    6: ("Försäkringskassan", "allowances coverage"),
    7: ("1177 / vårdcentral", "coverage payments primarycare"),
    8: ("EU-kort", "coverage"),
    9: ("Kronofogden", "bills recovery"),
    10: ("Betalningsanmärkning", "recovery"),
    11: ("Parkeringsanmärkning", "notices"),
    12: ("Kontrollavgift", "notices"),
    13: ("Transportstyrelsen / Polisen", "notices"),
    14: ("Förskola", ""),
    15: ("EU / EES", "allowances"),
    16: ("Uppehållsrätt", ""),
    17: ("Uppehållstillstånd", ""),
    18: ("Uppehållskort", ""),
    19: ("Utträdesavtalet", ""),
    20: ("AIRE", "before"),
    21: ("Digital brevlåda", "bills filing mail"),
    22: ("Anstånd / omprövning", "filing"),
    23: ("Föräldrapenning", "allowances"),
    24: ("Servicetid", "parked"),
    28: ("SEK", "allowances bills filing notices payments returns settlement"),
    29: ("Betalningsföreläggande", "recovery"),
    30: ("Hyresrätt", "findhome"),
    31: ("Bostadsrätt", "findhome"),
    32: ("Äganderätt", "findhome"),
    33: ("Andrahandskontrakt", "findhome"),
    34: ("Matavfall", "recycle"),
    35: ("Restavfall", "recycle"),
    36: ("Förpackningar", "recycle"),
    37: ("Pant", "returns"),
    38: ("Återvinningscentral", "recycle"),
    39: ("Soprum / miljörum", "recycle"),
    40: ("Sopnedkast", "recycle"),
    41: ("Mottagare / betalningsmottagare", "bills notices payments"),
    42: ("Belopp", "bills notices payments"),
    43: ("Förfallodatum", "bills notices"),
    44: ("OCR / referensnummer", "bills notices"),
    45: ("Tvättstuga", "washroom"),
    46: ("Fika", "friends officebreak"),
    47: ("Kontantkort", "mobile"),
    48: ("Förstahandskontrakt", "findhome"),
    49: ("Bostadsrättsförening / BRF", "findhome neighbours permissions recycle"),
    50: ("Hyresnämnden", "permissions"),
    51: ("Besittningsskydd", "lease"),
    52: ("Allemansrätten", "outdoors"),
    53: ("Självbetjäning", "farmstand"),
    54: ("Pantautomat", "returns"),
    55: ("Pantkvitto", "returns"),
    56: ("Förening", "findhome"),
    57: ("Grannar", "neighbours"),
    58: ("preliminärskatt", "payroll"),
    59: ("Inkomstdeklaration 1", "filing"),
    60: ("slutskattebesked", "settlement"),
    61: ("skattekonto", "settlement"),
    62: ("kvarskatt", "settlement"),
    63: ("F-skatt", "trader"),
    64: ("FA-skatt", "trader"),
    65: ("debiterad preliminärskatt", "trader"),
    66: ("moms", "trader"),
    67: ("Fastighetsnära insamling", "recycle"),
    68: ("Modersmålsundervisning", ""),
}

RESIDENCE = {
    "choose": (15,), "eu": (15, 16), "nordic": (3, 4), "ch": (17,),
    "other": (15, 17, 18), "uk": (17, 19), "wa": (16, 19),
}


def definitions(household, status):
    for number, (term, topics) in TERMS.items():
        for topic in topics.split():
            yield f"{topic}-def-{number}", term
    for number in RESIDENCE[status]:
        yield f"basis-def-{number}", TERMS[number][0]
    if household == "family":
        yield "pramnaps-def-7", TERMS[7][0]
        for number in (6, 14, 23, 68):
            yield f"checklist-def-{number}", TERMS[number][0]
    if household == "couple":
        yield "checklist-def-18", TERMS[18][0]
