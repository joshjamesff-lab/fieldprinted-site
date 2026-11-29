// Used by build.sh: copies source/prices.json into netlify/lib/default-prices.mjs, the starting
// price list for /api/prices and the staff Prices tab. Plain JS so every bundler handles it.
import fs from 'node:fs';
const data = JSON.parse(fs.readFileSync('source/prices.json', 'utf8'));
fs.writeFileSync('netlify/lib/default-prices.mjs',
  '// Made by build.sh from source/prices.json. Don\'t edit: change prices on the staff page, or in prices.json and deploy.\n' +
  'export default ' + JSON.stringify(data, null, 1) + ';\n');
