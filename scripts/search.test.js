// Run with node --test scripts/search.test.js after scripts/build.py.
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const assert = require('node:assert/strict');
const test = require('node:test');
const {createSearch} = require('../guide.js');

const home = readFileSync(join(__dirname, '../dist/index.html'), 'utf8');
const data = home.match(/<script [^>]*id="search-index"[^>]*>([\s\S]*?)<\/script>/);
assert.ok(data, 'Build the home page with the global search index first.');
const entries = JSON.parse(data[1]);
const search = createSearch(entries);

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
  ['pantautomat', 'returns']
]) {
  test(query, () => assert.equal(search(query)[0]?.id, expected));
}

test('Empty results and ambiguous deposits', () => {
  assert.deepEqual(search('xyzzzy'), []);
  assert.deepEqual(search('?!'), []);
  const ids = search('deposito').map(entry => entry.id);
  assert.ok(ids.includes('returns') && ids.includes('lease'));
});
