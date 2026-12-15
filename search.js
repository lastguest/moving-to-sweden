// Search Italian tasks and the Swedish words readers see on signs and forms.
const aliases = {
  departure: 'AIRE consolato ambasciata espatrio',
  rights: 'soggiorno cittadinanza residenza status permesso uppehållsrätt uppehållstillstånd',
  identity: 'registrazione iscrizione anagrafe residenza coordinamento samordningsnummer personnummer folkbokföring skatteverket',
  mobile: 'telefono sim cellulare kontantkort',
  coverage: 'copertura sanitaria sanità assicurazione TEAM',
  primarycare: 'medico dottore dottoressa medici dottori ambulatorio medica vårdcentral 1177',
  payments: 'identità digitale accedere banca conto bonifico swish bankid',
  mail: 'posta lettere casella kivra',
  findhome: 'casa affitto affitti alloggio appartamento annuncio annunci affittare',
  permissions: 'affitta locatore proprietario autorizzato autorizzazione subaffitto sublocazione consenso BRF andra hand',
  lease: 'deposito cauzione contratto disdetta preavviso caparra locazione',
  handover: 'utenze chiavi luce elettricità internet consegna',
  lavori: 'lavori ristrutturare ristrutturazione permessi',
  scuola: 'scuola scuole prescuola asilo iscrizione iscrivere iscrivo materna elementari bambini förskola',
  italiano: 'italiano madrelingua lingua madre modersmål modersmålsundervisning',
  congedi: 'congedo congedi parentale parentali maternità paternità föräldrapenning',
  ritiro: 'ritiro ritira ritirare accompagnare uscita',
  allowances: 'prestazioni assegno assegni sussidi sussidio contributi figli',
  payroll: 'stipendio salario trattenute busta paga',
  filing: 'tasse dichiarazione fiscale redditi',
  settlement: 'conguaglio rimborso fiscale',
  trader: 'autonomo partita IVA impresa',
  bills: 'fattura fatture bolletta bollette scadenza OCR',
  recovery: 'debito debiti crediti insolute sollecito inkasso kronofogden',
  notices: 'multa multe sanzione verbale ricorso contravvenzione contesto contestare parkeringsanmärkning kontrollavgift',
  parked: 'parcheggiare parcheggio parcheggi strisce sosta disco orario evitare tariffa',
  driving: 'velocità autovelox precedenza',
  returns: 'pant pantautomat pantkvitto vuoti deposito bottiglia bottiglie lattina lattine',
  recycle: 'imballaggio imballaggi cartone cartoni scatoloni plastica vetro metallo förpackningar',
  rifiuti: 'rifiuti spazzatura differenziata immondizia ingombranti soprum miljörum sopnedkast matavfall restavfall',
  washroom: 'lavanderia lavatrice bucato tvättstuga',
  neighbours: 'vicini rumore rumori festa silenzio quiete',
  checklist: 'checklist lista trasloco preparativi',
  solo: 'solo sola single singolo',
  couple: 'coppia partner conviventi'
};
const common = new Set(('a ad al all alla allo ai alle agli da dal dall dalla dalle di dei del dell della delle nell sull ' +
  'i gli le lo il la l in nel nella per un una uno e o mi si che chi come dove quando cosa ' +
  'mio mia miei posso devo sia fare chiedo chiede porto trovo trova trovare quale ' +
  'puo faccio sapere vorrei voglio svezia').split(' '));

function tokens(text) {
  return text.toLocaleLowerCase('it').normalize('NFD').replace(/\p{M}/gu, '')
    .match(/[\p{L}\p{N}]+/gu) || [];
}

// Scope exclusions take precedence over a strong keyword match.
function otherFine(phrase) {
  return /\b(velocita|autovelox|semaforo|semafori|fortkorning)\b/.test(phrase) &&
    /\b(mult[ae]|multat[oaie]|sanzion[ei]|verbal[ei]|ricors[oi]|contest\w*|contravvenzion[ei])\b/.test(phrase);
}

function searchMessage(query) {
  return otherFine(tokens(query).join(' '))
    ? 'La guida spiega come contestare gli avvisi di parcheggio. Per le altre multe verifica le istruzioni sul verbale.'
    : 'Nessun risultato. Prova con una parola in italiano o in svedese.';
}

function createSearch(entries) {
  const index = entries.map(entry => ({
    entry,
    title: tokens(entry.title),
    keywords: tokens(aliases[entry.id] || ''),
    body: tokens(entry.text)
  }));
  return query => {
    const terms = tokens(query).filter(word => !common.has(word));
    const phrase = terms.join(' ');
    const words = [...new Set(terms.filter(word => word.length > 1 && !['senza', 'con', 'svedese'].includes(word)))];
    if (!words.length || otherFine(phrase)) return [];

    // Keep negation attached to the mark, even in “senza il marchio del pant”.
    const noPant = /\b(senza|non (ha|hanno|c|riporta|riportano))( (marchio|simbolo|logo|scritta|etichetta))? pant\b/.test(phrase);
    const deposit = /\b(deposito|caparra|cauzione)\b/.test(phrase);
    const housing = /\b(casa|appartamento|affitto|locatore|alloggio|contratto)\b/.test(phrase);
    const pickup = /\b(ritir\w*|uscita)\b/.test(phrase) && /\b(scuola|figli[oae]?|bambin[ioae]|asilo)\b/.test(phrase)
      || /\bprendere (figli[oae]?|bambin[ioae])\b/.test(phrase);
    const parking = /\bparcheggi\w*\b/.test(phrase) &&
      !/\b(avvis[oi]|mult[ae]|verbal[ei]|ricorso|contest\w*|sanzion[ei]|penale|addebito|contravvenzione|kontrollavgift|parkeringsanmarkning)\b/.test(phrase);
    const matches = [];
    for (const {entry, title, keywords, body} of index) {
      if (noPant && entry.id === 'returns') continue;
      if (housing && deposit && ['returns', 'recovery'].includes(entry.id)) continue;
      let score = 0;
      for (const word of words) {
        const weight = words.length > 1 && ['casa', 'affitto', 'paga', 'pagare'].includes(word) ? 0.3 : 1;
        if (title.includes(word)) score += (keywords.includes(word) ? 12 : 10) * weight;
        else if (keywords.includes(word)) score += 8 * weight;
        else if (title.some(t => t.startsWith(word))) score += 6 * weight;
        else if (keywords.some(t => t.startsWith(word))) score += 4 * weight;
        else if (body.some(t => t.startsWith(word))) score += weight;
      }
      if (words.includes('pant') && entry.id === (noPant ? 'recycle' : 'returns')) score += 20;
      if (housing && deposit && entry.id === 'lease') score += 20;
      if (pickup && entry.id === 'ritiro') score += 20;
      if (parking && entry.id === 'parked') score += 20;
      if (entry.id === 'identity' && /\b(cambio residenza|codice fiscale svedese|anagrafe svedese)\b/.test(phrase)) score += 20;
      if (score >= Math.min(words.length, 2)) matches.push({entry, score});
    }
    // Drop incidental mentions if a title or a task keyword matches.
    matches.sort((a, b) => b.score - a.score);
    return matches.filter(match => match.score >= matches[0].score / 2).map(match => match.entry);
  };
}

if (typeof module !== 'undefined') module.exports = {createSearch, searchMessage};
