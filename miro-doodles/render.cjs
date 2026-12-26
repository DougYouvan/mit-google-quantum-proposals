#!/usr/bin/env node
'use strict';

// Regenerate four measured plates and an explicitly constructed comparison.
// No packages are required. Run "node render.cjs" from the project folder.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const pen = require('./curves.cjs');
const out = path.resolve(process.argv[2] || path.join(__dirname, 'rendered'));

// This particular table has no quoted fields, commas inside fields or empty rows.
const csv = fs.readFileSync(path.join(__dirname, 'data', 'Bell_XXY.csv'), 'utf8');
const [header, ...rows] = csv.trimEnd().split(/\r?\n/);
const keys = header.split(',');
const records = new Map([79, 83, 153, 165].map(i => [i, []]));
for (const row of rows) {
  const data = row.split(',');
  assert.equal(data.length, keys.length);
  const get = key => data[keys.indexOf(key)];
  const words = records.get(Number(get('original_circuit_index')));
  assert.ok(words, 'Unexpected circuit index');
  assert.equal(get('pair_basis'), 'XX');
  assert.equal(get('shot_number'), String(words.length + 1));
  const word = get('q105') + get('q104');
  assert.match(word, /^[01]{2}$/);
  words.push(word);
}

fs.mkdirSync(out, {recursive: true});
function save(name, svg) {
  fs.writeFileSync(path.join(out, name + '.svg'), svg + '\n', 'utf8');
}

// The two plates share one scale and origin so displacement remains visible.
function comparison(a, b) {
  const artwork = svg => svg.slice(svg.indexOf('<g>'), svg.lastIndexOf('</svg>'));
  return [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="880" viewBox="0 0 1200 880" stroke-linecap="round" stroke-linejoin="round">',
    '<title>Circuit 165 · Recorded order and a two-shot exchange</title>',
    '<desc>The yellow leaf almost hidden under blue on the left opens out on the right when shots 25 and 155 trade places.</desc>',
    '<rect width="1200" height="880" fill="#fcf6e8"/>',
    '<path d="M600 35V845" stroke="#d9ceba"/>',
    '<g text-anchor="middle" fill="#100f12" font-family="Georgia, serif" font-size="32">',
    '<text x="300" y="62">Recorded order</text>',
    '<text x="900" y="62">Shots 25 and 155 exchanged</text></g>',
    '<g transform="translate(300 472) scale(.66) translate(160 327)">' + artwork(a) + '</g>',
    '<g transform="translate(900 472) scale(.66) translate(160 327)">' + artwork(b) + '</g>',
    '</svg>'
  ].join('\n');
}

for (const [index, words] of records) {
  assert.equal(words.length, 384);
  const {measure, draw, take} = pen(words);
  const original = measure(words);
  save('circuit-' + index, draw(original));
  console.log(index, original.turns.length, 'turns, final position', original.x, original.y);
  if (index === 165) {
    assert.equal(words[24], '01');
    assert.equal(words[154], '10');
    const twin = measure(take(25, 155)); // take() uses one-based shot numbers
    assert.deepEqual(original.bins, twin.bins);
    for (let i = 0; i <= words.length; i++) {
      const dy = i >= 25 && i < 155 ? 2 : 0;
      assert.equal(twin.walk[i][0], original.walk[i][0]);
      assert.equal(twin.walk[i][1], original.walk[i][1] + dy);
    }
    save('constructed-25-155', draw(twin));
    save('comparison', comparison(draw(original), draw(twin)));
  }
}
