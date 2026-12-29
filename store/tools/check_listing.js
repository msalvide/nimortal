// Checks the Play store listing texts in store_listing.md against Play's limits.
// Usage: node store/tools/check_listing.js
const fs = require('fs');
const path = require('path');

const text = fs.readFileSync(path.join(__dirname, '..', 'store_listing.md'), 'utf8').replace(/\r\n/g, '\n');
const limits = { NAME: 30, SHORT: 80, FULL: 4000 };
let ok = true;
for (const lang of ['EN', 'ES']) {
  for (const [key, max] of Object.entries(limits)) {
    const m = text.match(new RegExp(`<!-- ${lang}:${key} -->\\n([\\s\\S]*?)\\n<!-- /${lang}:${key} -->`));
    if (!m) { console.log(`${lang} ${key}: missing`); ok = false; continue; }
    const n = [...m[1]].length;
    const pass = n <= max;
    ok = ok && pass;
    console.log(`${lang} ${key}: ${n} / ${max} ${pass ? 'OK' : 'TOO LONG'}`);
  }
}
process.exit(ok ? 0 : 1);
