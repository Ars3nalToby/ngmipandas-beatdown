// Deploy-time build for NGMI Pandas (runs on Vercel: `npm run build`, output in dist/).
//
// Why: index.html ships ~1.4 MB of JSX in a <script type="text/babel"> block. Without this step every
// visitor downloads Babel standalone (2.3 MB) and compiles the whole game in their browser before it can
// start, and Tailwind's play CDN generates the CSS live on every page load.
//
// What it does (index.html stays the single source file both models edit — nothing else changes):
//   1. compiles the text/babel block ONCE with the exact same Babel version (@babel/standalone 8.1.8) and
//      the exact same options its <script type="text/babel"> runner uses in the browser
//      (presets: react classic runtime + env), so the output behaves identically;
//   2. builds Tailwind CSS once (tailwindcss 3.4.17, same version the play CDN served), scanning index.html;
//   3. writes dist/index.html with a plain <script>, no Babel tag and no Tailwind CDN tag, and copies the
//      static files (icons, manifest).
// Rollback: in vercel.json set buildCommand "" and outputDirectory "." to serve index.html raw again.

import { readFileSync, writeFileSync, mkdirSync, rmSync, copyFileSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const DIST = join(ROOT, 'dist');
const t0 = Date.now();
const fail = msg => { console.error(`\n✖ build failed: ${msg}\n`); process.exit(1); };

let html = readFileSync(join(ROOT, 'index.html'), 'utf8');

// --- 1. compile the game script -------------------------------------------------------------
const OPEN = '<script type="text/babel">';
const a = html.indexOf(OPEN);
if (a < 0) fail('no <script type="text/babel"> block in index.html');
if (html.indexOf(OPEN, a + 1) >= 0) fail('more than one text/babel block (the build expects exactly one)');
const b = html.indexOf('</script>', a);
if (b < 0) fail('text/babel block is not closed');
const src = html.slice(a + OPEN.length, b);

const Babel = require('@babel/standalone');
let code;
try {
  code = Babel.transform(src, {
    filename: 'game.jsx',
    presets: [['react', { runtime: 'classic' }], 'env'], // = @babel/standalone's own script-tag defaults
    compact: false,
    comments: false,
  }).code;
} catch (e) {
  fail(`Babel could not compile the game script:\n${e.message}`);
}
if (/<\/script/i.test(code)) code = code.replace(/<\/script/gi, '<\\/script'); // never close the tag early
html = html.slice(0, a) + '<script>' + code + '\n  </script>' + html.slice(b + '</script>'.length);

// --- 2. drop the in-browser Babel + Tailwind CDN tags --------------------------------------
const dropTag = (re, name) => {
  if (!re.test(html)) fail(`could not find the ${name} <script> tag to remove`);
  html = html.replace(re, '');
};
dropTag(/[ \t]*<!--\s*Babel for in-browser JSX\s*-->\s*\n/, 'Babel comment');
dropTag(/[ \t]*<script src="https:\/\/unpkg\.com\/@babel\/standalone@[^"]+"><\/script>\s*\n/, 'Babel standalone');
dropTag(/[ \t]*<script src="https:\/\/cdn\.tailwindcss\.com[^"]*"><\/script>\s*\n/, 'Tailwind CDN');

// --- 3. Tailwind CSS at build time ---------------------------------------------------------
rmSync(DIST, { recursive: true, force: true });
mkdirSync(DIST, { recursive: true });
const twIn = join(DIST, '.tw-in.css');
writeFileSync(twIn, '@tailwind base;\n@tailwind components;\n@tailwind utilities;\n');
const twBin = join(dirname(require.resolve('tailwindcss/package.json')), 'lib', 'cli.js');
try {
  execFileSync(process.execPath, [twBin, '-c', join(ROOT, 'tailwind.config.cjs'), '-i', twIn, '-o', join(DIST, 'tailwind.css'), '--minify'], { stdio: ['ignore', 'ignore', 'pipe'] });
} catch (e) {
  fail(`Tailwind build failed:\n${e.stderr || e.message}`);
}
rmSync(twIn);
// The play CDN appended its <style> to the end of <head>, after the game's own <style> block, so keep that order.
html = html.replace('</head>', '  <link rel="stylesheet" href="/tailwind.css" />\n</head>');

// --- 4. write dist -------------------------------------------------------------------------
writeFileSync(join(DIST, 'index.html'), html);
for (const f of ['manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png']) {
  if (existsSync(join(ROOT, f))) copyFileSync(join(ROOT, f), join(DIST, f));
}

const kb = n => (n / 1024).toFixed(0) + ' KB';
console.log(`✔ built dist/ in ${((Date.now() - t0) / 1000).toFixed(1)} s — index.html ${kb(html.length)}, tailwind.css ${kb(readFileSync(join(DIST, 'tailwind.css')).length)}`);
