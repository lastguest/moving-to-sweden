# Manutenzione della Guida pratica alla vita in Svezia

Il sito pubblico è in italiano per chi parte dall’Italia. La home apre direttamente uno dei tre percorsi familiari. La guida permette di scegliere, indipendentemente dalla provenienza, lo status pertinente per la singola persona, anche nelle famiglie con più cittadinanze. Tutti i percorsi funzionano senza JavaScript.

## Perimetro editoriale e distribuzione

Una home e quattro schede pilota indicizzabili, 21 percorsi personalizzati e un indice statico. I vecchi URL servono un breve avviso in italiano con link alla home. Sono esclusi dalla sitemap e marcati noindex. Le traduzioni e i materiali sugli altri paesi rimangono nei TSV e nello storico Git. Per una futura riattivazione, riesaminare le fonti e le traduzioni, aggiornare PUBLIC_EDITIONS nel generatore e ripristinare navigazione, metadata multilingue e relativi test.

Per la ricerca partire dalle domande delle comunità italiane in Svezia: documenti per chi parte dall’Italia, ricongiungimento nelle famiglie miste, affitti e servizi per i figli. Preparare brevi risposte con fonte primaria e collegamento diretto alla sezione pertinente. Per eventuale promozione privilegiare associazioni italiane e gruppi di nuovi arrivati, rispettare le regole dei moderatori e ottenere approvazione prima di ogni invio. Dedicare la manutenzione alle scadenze e alle informazioni italiane e svedesi ad alto impatto.

## Aprire e verificare

La build genera il sito in `dist/`. Dopo la generazione si può aprire `dist/index.html` anche offline. Con Python 3.10 o successivo, dalla cartella del progetto:

```sh
python3 scripts/build.py
python3 scripts/test.py
python3 -m http.server 8000 --directory dist
```

Aprire http://localhost:8000/. Ogni combinazione ha un file HTML condivisibile. I percorsi relativi funzionano nella sottocartella Pages. La lista in routes.html funziona senza JavaScript. Le spunte sono promemoria temporanei della pagina. Nessun account, tracciamento o dipendenza lato server.

## Pubblicare su GitHub Pages

Il workflow in `.github/workflows/pages.yml` esegue i test, prepara l’artefatto statico e lo distribuisce su GitHub Pages al push su main. In Settings → Pages selezionare GitHub Actions. Per ripetere il deployment aprire Actions → Publish guides → Run workflow. Il job deploy espone il collegamento al sito.

## Modificare contenuti e fonti

I file TSV in data/ contengono una chiave e cinque traduzioni nell’ordine inglese, italiano, spagnolo, francese e tedesco. Per i nuovi testi compilare la colonna italiana e usare — nelle lingue parcheggiate. sources.tsv identifica ente e pagina consultata. scripts/build.py associa affermazioni e fonti e produce le pagine complete. Ricontrollare gli atti e le pagine delle autorità prima di aggiornare la data di verifica nel generatore. Riesaminare le soglie previdenziali a ogni aggiornamento annuo, le procedure dopo riforme e i link a ogni rilascio.

Verifica editoriale sulle fonti amministrative al 7 dicembre 2026. I requisiti dal 1° gennaio 2027 sono contrassegnati con la data di efficacia. Le condizioni di contratti, scuole, singoli servizi, tariffe e attese locali richiedono verifica individuale. Le abitudini sono descritte tramite situazioni osservabili e domande da porre. Il sito non riporta una sanzione forfettaria per appannamento, né confronti quantitativi sui controlli tra paesi.

## Cartografia

La carta schematica Italia–Svezia usa i confini in pubblico dominio di [Natural Earth, scala 1:110m](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/). La risorsa SVG è inclusa localmente.

## Revisione editoriale obbligatoria

Per ogni nuovo argomento, identificare enti, abbreviazioni, parole svedesi e concetti tecnici in italiano. Tradurli alla prima occorrenza o associare il passaggio in scripts/terms.py a una definizione breve in data/glossary.tsv con fonte primaria. Separare il significato dai requisiti personali. Controllare anche anteprime, landing, figure e checklist. Usare gli elementi details/summary nativi e verificare apertura da tastiera e tocco, con JavaScript disattivato. Inserire un piccolo esempio annotato se aiuta a riconoscere un documento o a prendere una decisione. Per facsimili usare dati fittizi inutilizzabili, un'etichetta di esempio e traduzioni accanto ai campi.

Classificare ogni scheda come regola, consiglio o prassi. Le fonti informative ricevono il globo, i collegamenti diretti a operazioni un verbo e la freccia. Verificare il destinatario di ciascun link operativo senza inviare dati. La sitemap contiene soltanto la home e le schede multa-parcheggio.html, imballaggi.html, italiano-a-scuola.html e verificare-locatore.html. Ogni voce ha il proprio canonical. Le altre pagine restano noindex. Il sito rimane senza pubblicità. Prima di eventuali ricavi rivalutare condizioni di GitHub Pages, idoneità AdSense e obblighi di consenso, inclusi i requisiti Google sulla CMP per eventuali annunci personalizzati in SEE, Regno Unito e Svizzera.

Tavole tecniche: progettare una griglia leggibile anche a 360 px, proporzioni riconoscibili, linee di sezione e richiami numerati riferiti a una legenda testuale localizzata. Testo e importi devono essere testo HTML/SVG esatto. Verificare screenshot desktop e mobile prima del rilascio. Le figure devono spiegare dove leggere un dato o come riconoscere una situazione concreta.

La guida aiuta chi si trasferisce a interpretare le aspettative reciproche e scegliere comportamenti pratici. Evitare graduatorie morali fra paesi. Per ogni esempio culturale descrivere una situazione osservabile, più di una spiegazione plausibile e un gesto che il lettore può provare, rispettando i propri modi e quelli altrui. Un episodio personale può suggerire una domanda, ma non stabilisce una regola nazionale. Applicare lo stesso criterio a tutte le provenienze.

Ogni sottocapitolo che introduce termini specialistici termina con un solo glossario visibile. Registrare grafia svedese, alias, definizione italiana e fonte primaria. Usare il corsivo e `lang="sv"` per i termini svedesi e il tondo per i marchi. Collegare ogni occorrenza definita alla voce del sottocapitolo con † in apice preceduto da uno spazio sottile non separabile. Verificare i collegamenti da tastiera e con il tocco anche senza JavaScript. In `data/emphasis.tsv` evidenziare una breve azione, condizione o scadenza.

Organizzare la guida per compiti. Assegnare a ogni sottocapitolo un H3 specifico, un indirizzo stabile e una voce nell’indice gerarchico. Riunire schema, regola, consiglio, fonti e definizioni nel sottocapitolo pertinente. Distinguere gli incontri sul lavoro dalla vita sociale privata.

La home mantiene un solo H1, la mappa Italia–Svezia e tre grandi link HTML sotto «Consulta la guida». Verificare la destinazione dei link diretti, la scelta indipendente dello status nella guida e la navigazione senza JavaScript. Nelle pagine guida controllare su desktop basso che l’indice completamente aperto scorra fino all’ultima voce. Dopo il deploy verificare home, percorsi e risorse sotto il sottopercorso pubblico.

## Google Search Console

Usare la proprietà con prefisso URL esatto `https://lastguest.github.io/moving-to-sweden/`. Per la verifica HTML, salvare il file originale fornito da Google in `verification/` alla radice del repository e tracciarlo in Git. La build copia i file `google*.html` con lo stesso nome e contenuto nella radice del sito Pages. Mantenere il file nei deploy successivi. Dopo la pubblicazione controllare che il relativo URL restituisca il file, poi selezionare Verifica nella proprietà.

Inviare `https://lastguest.github.io/moving-to-sweden/sitemap.xml`, che contiene i cinque URL ammessi. Usare Controllo URL per verificare lo stato della home. Nel rapporto Rendimento selezionare gli ultimi 28 giorni e registrare intervallo, clic, impressioni e query disponibili. Questi dati misurano la visibilità nella ricerca Google. Visualizzazioni e cloni GitHub riguardano il repository.
