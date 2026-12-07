const nav = document.querySelector('.toc nav');
const lookup = nav.querySelector('.lookup');
const input = lookup.querySelector('input');
const clear = lookup.querySelector('button');
const status = lookup.querySelector('[role=status]');
const topics = nav.querySelector('.topics');
const results = nav.querySelector('.results');
const normalize = text => text.toLocaleLowerCase('it').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const aliases = {
  notices: 'multa multe sanzione verbale ricorso contravvenzione',
  parked: 'multa multe parcheggio strisce',
  recovery: 'multe insolute recupero crediti',
  driving: 'multe velocità autovelox precedenza',
  identity: 'numero di coordinamento samordningsnummer anagrafe',
  returns: 'pant pantautomat pantkvitto vuoti deposito cauzione',
  settlement: 'conguaglio tasse rimborso fiscale'
};
const index = [...topics.querySelectorAll('a')].map(link => {
  const target = document.getElementById(link.hash.slice(1));
  const title = link.textContent.trim();
  const group = link.closest('details')?.querySelector('summary').textContent || '';
  return {link, title, group, key: normalize(title), tokens: normalize([title, target.innerText, aliases[target.id] || ''].join(' ')).split(/[^\p{L}\p{N}]+/u)};
});
function highlight() {
  nav.querySelectorAll('a').forEach(link => {
    if (link.hash === location.hash) {
      link.setAttribute('aria-current','location');
      const group = link.closest('details');
      if (group) group.open = true;
    } else link.removeAttribute('aria-current');
  });
}
function search() {
  const words = normalize(input.value.trim()).split(/\s+/).filter(Boolean);
  const searching = words.length > 0;
  topics.hidden = searching;
  clear.hidden = !input.value;
  results.hidden = !searching;
  results.replaceChildren();
  status.textContent = '';
  if (!searching) return;
  const matches = index.filter(entry => words.every(word => entry.tokens.some(token => token.startsWith(word))));
  matches.sort((a,b) => Number(words.every(w => b.key.includes(w))) - Number(words.every(w => a.key.includes(w))));
  for (const entry of matches) {
    const result = entry.link.cloneNode(true);
    if (entry.group) {
      const context = document.createElement('small');
      context.textContent = entry.group;
      result.append(context);
    }
    results.append(result);
  }
  status.textContent = matches.length ? 'Risultati: ' + matches.length : 'Nessun risultato. Prova con un altro termine.';
  highlight();
}
function reset() { input.value = ''; search(); input.focus(); }
input.addEventListener('input', search);
input.addEventListener('keydown', e => { if (e.key === 'Escape') reset(); });
clear.addEventListener('click', reset);
window.addEventListener('hashchange', highlight);
lookup.hidden = false;
highlight();
