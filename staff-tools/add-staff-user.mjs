#!/usr/bin/env node
// Make a sign-in line for the staff page. Needs only Node (the same Node the deploy uses).
//
//   node staff-tools/add-staff-user.mjs josh
//   node staff-tools/add-staff-user.mjs --secret
//
// Type the password when asked (nothing shows as you type). It prints one line like
//   josh:scrypt$16384$8$1$....$....
// Add that line to the STAFF_USERS environment variable in Netlify, with a comma between
// people. Only the scrambled hash is stored, never the password. Don't paste these lines into a chat.
import crypto from 'node:crypto';
import readline from 'node:readline';
import { hashPassword } from '../netlify/lib/staff-core.mjs';

// Prompts that don't show what you type. Lines are queued, so a fast paste isn't lost.
let rl = null;
const lines = [], waiting = [];
function ask(question) {
  if (!rl) {
    rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: process.stdin.isTTY === true });
    rl._writeToOutput = () => {};
    rl.on('line', (l) => { if (waiting.length) waiting.shift()(l); else lines.push(l); });
    rl.on('close', () => { while (waiting.length) waiting.shift()(''); });
  }
  process.stdout.write(question);
  return new Promise((resolve) => {
    const finish = (a) => { process.stdout.write('\n'); resolve(a); };
    if (lines.length) finish(lines.shift()); else waiting.push(finish);
  });
}
const done = () => { if (rl) rl.close(); };

const args = process.argv.slice(2);
if (args.length === 1 && args[0] === '--secret') {
  console.log(crypto.randomBytes(48).toString('base64url'));
} else if (args.length !== 1 || !/^[a-z0-9._-]{1,32}$/.test(args[0].toLowerCase())) {
  console.log('Use:  node staff-tools/add-staff-user.mjs <name>     or     node staff-tools/add-staff-user.mjs --secret');
  process.exit(1);
} else {
  const name = args[0].toLowerCase();
  const pw = await ask(`Password for ${name} (12 characters or more): `);
  if (pw.length < 12) { console.log('Use at least 12 characters. Nothing was made.'); done(); process.exit(1); }
  if ((await ask('Type it again: ')) !== pw) { console.log("Those didn't match. Nothing was made."); done(); process.exit(1); }
  done();
  console.log(`\n${name}:${hashPassword(pw)}\n`);
  console.log('Add that line to STAFF_USERS in Netlify (commas between people), then redeploy.');
}
