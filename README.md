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
