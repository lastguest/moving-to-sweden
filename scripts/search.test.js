// Run with node --test scripts/search.test.js after scripts/build.py.
const assert = require('node:assert/strict');
const test = require('node:test');
const {createSearch, searchMessage} = require('../search.js');
const entries = require('../dist/indice.js');
const search = createSearch(entries);

test('Each indexed title points to its own destination', () => {
  for (const {title, id} of entries) assert.equal(search(title)[0]?.id, id, title);
});

for (const [query, expected] of [
  ['Come contesto una multa?', 'notices'],
  ['Dove porto gli imballaggi?', 'recycle'],
  ['Come chiedo l’italiano a scuola per mio figlio?', 'italiano'],
  ['Come verifico che chi mi affitta casa sia autorizzato?', 'permissions'],
  ['Dove posso parcheggiare senza prendere una multa?', 'parked'],
  ['Dove porto le bottiglie di plastica con il pant?', 'returns'],
  ['Dove porto le bottiglie di plastica senza pant?', 'recycle'],
  ['Come verifico chi mi affitta casa?', 'permissions'],
  ['Posso fare lavori nella casa in affitto?', 'lavori'],
  ['cauzione affitto', 'lease'],
  ['lavanderia', 'washroom'],
  ['tvattstuga', 'washroom'],
  ['MODERSMÅL', 'italiano'],
  ['förpackningar', 'recycle'],
  ['kontrollavgift', 'notices'],
  ['pantautomat', 'returns'],
  ['Dove porto le bottiglie senza marchio pant?', 'recycle'],
  ['Bottiglia senza il marchio pant', 'recycle'],
  ['Lattine con il simbolo PANT', 'returns'],
  ['La bottiglia non ha il simbolo del pant', 'recycle'],
  ['Come recupero il deposito della casa?', 'lease'],
  ['Come recupero la cauzione dell’affitto?', 'lease'],
  ['Cambio residenza', 'identity'],
  ['Codice fiscale svedese', 'identity'],
  ['Iscrizione all’anagrafe svedese', 'identity'],
  ['personnummer', 'identity'],
  ['iscrizione AIRE', 'departure'],
  ['Congedo parentale', 'congedi'],
  ['sussidi figli', 'allowances'],
  ['Dove trovo un dottore?', 'primarycare'],
  ['medico di base', 'primarycare'],
  ['assistenza sanitaria', 'coverage'],
  ['scuole', 'scuola'],
  ['bambini', 'scuola'],
  ['iscrizione a scuola', 'scuola'],
  ['Chi può ritirare mio figlio da scuola?', 'ritiro'],
  ['Chi può prendere mio figlio all’asilo?', 'ritiro'],
  ['Come prendere l’italiano a scuola?', 'italiano'],
  ['Dove trovare una casa in affitto?', 'findhome'],
  ['Come pago il parcheggio?', 'parked'],
  ['Contestare una multa di parcheggio', 'notices'],
  ['acqua e luce', 'handover'],
  ['conto in banca', 'payments'],
  ['checklist', 'checklist'],
  ['autovelox', 'driving']
]) {
  test(query, () => assert.equal(search(query)[0]?.id, expected));
}

test('Empty results and ambiguous deposits', () => {
  assert.deepEqual(search('xyzzzy'), []);
  assert.deepEqual(search('?!'), []);
  const ids = search('deposito').map(entry => entry.id);
  assert.ok(ids.includes('returns') && ids.includes('lease'));
});

test('Do not apply parking procedures to other fines', () => {
  for (const q of ['Come contesto una multa per eccesso di velocità?', 'multa autovelox',
                   'ricorso per il semaforo rosso']) {
    assert.deepEqual(search(q), []);
    assert.match(searchMessage(q), /parcheggio/);
  }
  assert.doesNotMatch(searchMessage('xyzzzy'), /parcheggio/);
});

test('Do not offer the opposite procedure as an alternative', () => {
  assert.ok(!search('Bottiglia senza il marchio pant').some(e => e.id === 'returns'));
  assert.ok(!search('Recupero deposito casa').some(e => ['returns','recovery'].includes(e.id)));
});
