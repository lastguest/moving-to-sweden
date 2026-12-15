const aliases = {
  notices: 'multa multe sanzione verbale ricorso contravvenzione contesto contestare parkeringsanmärkning kontrollavgift',
  parked: 'parcheggiare parcheggio parcheggi strisce sosta disco orario evitare',
  recovery: 'multe insolute recupero crediti',
  driving: 'multe velocità autovelox precedenza',
  identity: 'numero coordinamento samordningsnummer anagrafe personnummer folkbokföring',
  returns: 'pant pantautomat pantkvitto vuoti deposito cauzione bottiglie lattine',
  recycle: 'imballaggi cartone plastica vetro metallo förpackningar',
  rifiuti: 'rifiuti differenziata soprum miljörum sopnedkast matavfall restavfall',
  washroom: 'lavanderia lavatrice bucato tvättstuga',
  scuola: 'scuola prescuola asilo iscrizione scuola materna förskola',
  italiano: 'italiano madrelingua lingua madre modersmål modersmålsundervisning',
  permissions: 'affitta locatore autorizzato autorizzazione subaffitto sublocazione consenso BRF andra hand',
  lavori: 'lavori ristrutturare ristrutturazione permessi',
  findhome: 'casa affitto annuncio',
  lease: 'deposito cauzione contratto preavviso',
  settlement: 'conguaglio tasse rimborso fiscale'
};
const common = new Set(('a ad al alla allo ai alle agli da dal dalla dalle di dei del della delle ' +
  'i gli le lo il la l in nel nella per un una uno e o mi si che chi come dove quando cosa ' +
  'mio mia miei posso devo sia fare chiedo porto prendere trova').split(' '));

function tokens(text) {
  return text.toLocaleLowerCase('it').normalize('NFD').replace(/\p{M}/gu, '')
    .match(/[\p{L}\p{N}]+/gu) || [];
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
    const words = [...new Set(terms.filter(word => word !== 'senza' && word !== 'con'))];
    const without = terms.some((term, i) => term === 'senza' && terms[i + 1] === 'pant');
    const matches = [];
    for (const {entry, title, keywords, body} of index) {
      if (without && entry.id === 'returns') continue;
      let score = 0;
      for (const word of words) {
        // Keep the action more specific than the generic subject of a housing question.
        const weight = words.length > 1 && ['casa', 'affitto', 'paga'].includes(word) ? 0.3 : 1;
        if (title.includes(word)) score += (keywords.includes(word) ? 12 : 10) * weight;
        else if (keywords.includes(word)) score += 8 * weight;
        else if (title.some(t => t.startsWith(word))) score += 6 * weight;
        else if (keywords.some(t => t.startsWith(word))) score += 4 * weight;
        else if (body.some(t => t.startsWith(word))) score += weight;
      }
      if (words.includes('pant') && entry.id === (without ? 'recycle' : 'returns')) score += 20;
      if (score >= Math.min(words.length, 2) && score > 0) matches.push({entry, score});
    }
    return matches.sort((a, b) => b.score - a.score).map(match => match.entry);
  };
}

function setupSearch(data) {
  const directory = document.querySelector('.directory');
  if (directory && window.matchMedia('(min-width: 861px)').matches) directory.open = true;
  const lookup = document.querySelector('.lookup');
  const input = document.getElementById('lookup');
  const clear = lookup.querySelector('button');
  const status = lookup.querySelector('[role=status]');
  const topics = document.querySelector('.topics');
  const results = document.querySelector('.results');
  const search = createSearch(JSON.parse(data.textContent));

  function render() {
    const query = input.value.trim();
    topics.hidden = !!query;
    clear.hidden = !input.value;
    results.hidden = !query;
    results.replaceChildren();
    status.textContent = '';
    if (!query) return;
    const matches = search(query);
    if (!matches.length) {
      status.textContent = 'Nessun risultato. Prova con una parola in italiano o in svedese.';
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'show-topics';
      button.textContent = 'Mostra tutti gli argomenti';
      button.addEventListener('click', reset);
      results.append(button);
      return;
    }
    status.textContent = matches.length === 1 ? '1 risultato' : matches.length + ' risultati';
    for (const entry of matches) {
      const result = document.createElement('a');
      result.href = entry.href;
      result.textContent = entry.title;
      const context = document.createElement('small');
      context.textContent = entry.group;
      result.append(context);
      results.append(result);
    }
  }

  function update() {
    render();
    history.replaceState({...history.state, query: input.value}, '');
  }
  function reset() {
    input.value = '';
    update();
    input.focus();
  }
  function restore() {
    input.value = history.state?.query || '';
    if (input.value) {
      const panel = lookup.closest('details');
      if (panel) panel.open = true;
    }
    render();
  }

  input.addEventListener('input', update);
  function keyboard(event) {
    if (event.isComposing) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      reset();
    } else if (event.key === 'Enter' && event.target === input) {
      event.preventDefault();
      results.querySelector('a, button')?.focus();
    }
  }
  lookup.addEventListener('keydown', keyboard);
  results.addEventListener('keydown', keyboard);
  clear.addEventListener('click', reset);
  window.addEventListener('popstate', restore);
  lookup.hidden = false;
  restore();
}

if (typeof document !== 'undefined') {
  const data = document.getElementById('search-index');
  if (data) setupSearch(data);
} else {
  module.exports = {createSearch};
}
