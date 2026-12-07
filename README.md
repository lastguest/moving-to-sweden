# Moving to Sweden

Guida statica in cinque lingue. Per ogni paese sono disponibili la lingua locale e l’inglese. Inghilterra e Regno Unito condividono la guida inglese. La provenienza determina le pratiche di partenza. Lo status si sceglie separatamente per ogni persona. La pagina iniziale è in italiano, con status ancora da scegliere.

## Aprire e verificare

L’archivio comprende il sito già generato in `dist/`. Aprire `dist/index.html` anche offline. Con Python 3.10 o successivo, dalla cartella del progetto:

```sh
python3 scripts/build.py
python3 scripts/test.py
python3 -m http.server 8000 --directory dist
```

Aprire http://localhost:8000/. Ogni combinazione ha un file HTML condivisibile. I percorsi relativi funzionano nella sottocartella Pages. La lista in routes.html funziona senza JavaScript. Le spunte sono promemoria temporanei della pagina. Nessun account, tracciamento o dipendenza lato server.

## Pubblicare su GitHub Pages

Il workflow in `.github/workflows/pages.yml` esegue i test, prepara l’artefatto statico e lo distribuisce su GitHub Pages al push su main. In Settings → Pages selezionare GitHub Actions. Per ripetere il deployment aprire Actions → Publish guides → Run workflow. Il job deploy espone il collegamento al sito.

## Modificare contenuti e fonti

I file TSV in data/ contengono una chiave e cinque traduzioni nell’ordine inglese, italiano, spagnolo, francese e tedesco. Il trattino lungo è ammesso solo per note di partenza in lingue non offerte. sources.tsv identifica ente e pagina consultata. scripts/build.py associa affermazioni e fonti e produce le pagine complete. Ricontrollare gli atti e le pagine delle autorità prima di aggiornare la data di verifica nel generatore. Riesaminare le soglie previdenziali a ogni aggiornamento annuo, le procedure dopo riforme e i link a ogni rilascio.

Verifica editoriale sulle fonti amministrative al 7 dicembre 2026. I requisiti dal 1° gennaio 2027 sono contrassegnati con la data di efficacia. Le condizioni di contratti, scuole, singoli servizi, tariffe e attese locali richiedono verifica individuale. Le abitudini sono descritte tramite situazioni osservabili e domande da porre. Il sito non riporta una sanzione forfettaria per appannamento, né confronti quantitativi sui controlli tra paesi.

## Cartografia

La carta schematica della Svezia usa i confini in pubblico dominio di [Natural Earth, scala 1:110m](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/). La risorsa SVG è inclusa localmente.

## Revisione editoriale obbligatoria

Per ogni nuovo argomento, identificare enti, abbreviazioni, parole svedesi e concetti tecnici in ciascuna lingua. Tradurli alla prima occorrenza o associare il passaggio in scripts/terms.py a una definizione breve in data/glossary.tsv con fonte primaria. Separare il significato dai requisiti personali. Controllare anche anteprime, landing, figure e checklist. Usare gli elementi details/summary nativi e verificare apertura da tastiera e tocco, con JavaScript disattivato. Inserire un piccolo esempio annotato se aiuta a riconoscere un documento o a prendere una decisione. Per facsimili usare dati fittizi inutilizzabili, un'etichetta di esempio e traduzioni accanto ai campi.

Classificare ogni scheda come regola, consiglio o prassi. Le fonti informative ricevono il globo, i collegamenti diretti a operazioni un verbo e la freccia. Verificare il destinatario di ciascun link operativo senza inviare dati. Conservare le nove landing indicizzabili. Il sito rimane senza pubblicità. Prima di eventuali ricavi rivalutare condizioni di GitHub Pages, idoneità AdSense e obblighi di consenso, inclusi i requisiti Google sulla CMP per eventuali annunci personalizzati in SEE, Regno Unito e Svizzera.

Tavole tecniche: progettare una griglia leggibile anche a 360 px, proporzioni riconoscibili, linee di sezione e richiami numerati riferiti a una legenda testuale localizzata. Testo e importi devono essere testo HTML/SVG esatto. Verificare screenshot desktop e mobile prima del rilascio. Le figure devono spiegare dove leggere un dato o come riconoscere una situazione concreta.

La guida aiuta chi si trasferisce a interpretare le aspettative reciproche e scegliere comportamenti pratici. Evitare graduatorie morali fra paesi. Per ogni esempio culturale descrivere una situazione osservabile, più di una spiegazione plausibile e un gesto che il lettore può provare, rispettando i propri modi e quelli altrui. Un episodio personale può suggerire una domanda, ma non stabilisce una regola nazionale. Applicare lo stesso criterio a tutte le provenienze.

Each mini-chapter ends with one visible, localized Glossary whenever terms occur. Add the Swedish spelling, translated aliases, a concise definition in all five languages and its primary source to the glossary data and matcher. In prose, mark Swedish vocabulary with Swedish language metadata and italics. Keep product names in roman type. Use a superscript dagger after a narrow nonbreaking space and real fragment link for each defined occurrence. Keep source and action links separate. Test keyboard and touch navigation with scripts disabled. Record deliberate emphasis in data/emphasis.tsv across all five languages: select a short duty, deadline, condition or action, never an entire paragraph.

Organize guides by reader task. Give each subchapter a stable fragment, localized H3 and position in the hierarchical contents. Keep diagrams, callouts, sources and term definitions inside that task. Keep workplace interactions separate from private social situations.
