#!/usr/bin/env node
// Huajuan v1.1 compat layer installer for Dream Skin 1.5.19.
// Usage:
//   node compat/install/install-compat.cjs              install / update (idempotent)
//   node compat/install/install-compat.cjs --uninstall  revert to the original injector
//   add --engine <dir> if the engine is not at %LOCALAPPDATA%\CodexDreamSkin\engine
// After install or uninstall, re-apply your theme from the Dream Skin tray menu.
'use strict';
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process');

const args = process.argv.slice(2);
const uninstall = args.includes('--uninstall') || args.includes('--revert');
const ei = args.indexOf('--engine');
const engine = ei >= 0 ? path.resolve(args[ei + 1]) : path.join(process.env.LOCALAPPDATA || '', 'CodexDreamSkin', 'engine');
const assets = path.join(engine, 'assets');
const injector = path.join(engine, 'scripts', 'injector.mjs');
const renderer = path.join(assets, 'renderer-inject.js');
const backupDir = path.join(engine, 'huajuan-compat-backup');
const compatSrc = path.join(__dirname, '..');
const MARK_BEGIN = '/* huajuan-compat:begin */';
const MARK_END = '/* huajuan-compat:end */';

const MAP = {
  'codex-shell-grove': ['grove-compat.css'], 'codex-shell-grove-en': ['grove-compat.css'],
  'codex-shell-folio': ['folio-compat.css'], 'codex-shell-folio-en': ['folio-compat.css'],
  'codex-shell-celestial': ['celestial-compat.css'], 'codex-shell-celestial-en': ['celestial-compat.css'],
  'codex-shell-night': ['night-compat.css'], 'codex-shell-night-en': ['night-compat.css'],
  'codex-shell-mistlake': ['mistlake-compat.css'], 'codex-shell-mistlake-en': ['mistlake-compat.css'],
  'codex-shell-paper': ['paper-compat.css', 'paper-immersive.css'],
  'codex-shell-paper-en': ['paper-compat.css', 'paper-immersive.css', 'paper-compat-en.css'],
};
const FILES = [...new Set(Object.values(MAP).flat())];
const IDS = Object.keys(MAP);

function die(msg) { console.error('HUAJUAN-COMPAT: FAIL - ' + msg); process.exit(1); }
function check(file) {
  const r = spawnSync(process.execPath, ['--check', file], { encoding: 'utf8' });
  if (r.status !== 0) throw new Error('syntax check failed: ' + file + '\n' + r.stderr);
}

if (!fs.existsSync(injector)) die('injector not found: ' + injector + ' (use --engine <dir>)');
const injBak = path.join(backupDir, 'injector.mjs.orig');
const renBak = path.join(backupDir, 'renderer-inject.js.orig');

if (uninstall) {
  if (!fs.existsSync(injBak)) die('no backup found in ' + backupDir + '; nothing to revert');
  fs.copyFileSync(injBak, injector);
  if (fs.existsSync(renBak)) fs.copyFileSync(renBak, renderer);
  const listFile = path.join(backupDir, 'added-files.json');
  if (fs.existsSync(listFile)) for (const f of JSON.parse(fs.readFileSync(listFile, 'utf8'))) {
    const p = path.join(assets, f); if (fs.existsSync(p)) fs.unlinkSync(p);
  }
  for (const f of FILES) { const b = path.join(backupDir, f + '.orig'); if (fs.existsSync(b)) fs.copyFileSync(b, path.join(assets, f)); }
  fs.rmSync(backupDir, { recursive: true, force: true });
  console.log('HUAJUAN-COMPAT: reverted. Re-apply your theme from the Dream Skin tray menu.');
  process.exit(0);
}

// 1) Back up originals once (never overwrite an existing backup, so re-runs stay safe).
fs.mkdirSync(backupDir, { recursive: true });
let inj = fs.readFileSync(injector, 'utf8');
if (!fs.existsSync(injBak)) {
  if (inj.includes(MARK_BEGIN)) die('injector already patched but backup is missing; reinstall Dream Skin 1.5.19 first');
  fs.copyFileSync(injector, injBak);
}
if (fs.existsSync(renderer) && !fs.existsSync(renBak)) fs.copyFileSync(renderer, renBak);
const listFile = path.join(backupDir, 'added-files.json');
if (!fs.existsSync(listFile)) {
  const added = [];
  for (const f of FILES) {
    const p = path.join(assets, f);
    if (fs.existsSync(p)) fs.copyFileSync(p, path.join(backupDir, f + '.orig')); else added.push(f);
  }
  fs.writeFileSync(listFile, JSON.stringify(added));
}

const snapshot = { inj: fs.readFileSync(injector), ren: fs.existsSync(renderer) ? fs.readFileSync(renderer) : null };
try {
  // 2) Patch injector: always start from the pristine backup so the result is identical on every run.
  inj = fs.readFileSync(injBak, 'utf8');
  const re = /const combinedCss = ([\s\S]*?);\r?\n/;
  const m = inj.match(re);
  if (!m) throw new Error('unrecognised injector (expected Dream Skin 1.5.19); nothing changed');
  const block = MARK_BEGIN + '\n  const huajuanCompatMap = ' + JSON.stringify(MAP) + ';\n' +
    '  const huajuanCompatCss = (await Promise.all((huajuanCompatMap[loadedTheme.theme.id] || []).map((f) =>\n' +
    '    fs.readFile(path.join(root, "assets", f), "utf8").catch(() => "")))).join("\\n");\n  ' + MARK_END + '\n';
  inj = inj.replace(re, (all, expr) => block + '  const combinedCss = (' + expr + ') + "\\n" + huajuanCompatCss;\n');
  // 3) Renderer: extend the compat-route id list if this build has one (optional).
  let ren = snapshot.ren ? fs.readFileSync(renBak, 'utf8') : null;
  if (ren) ren = ren.replace(/\[((?:"codex-shell-[a-z-]+",\s*)*"codex-shell-[a-z-]+")\]\.includes\(themeConfig\.id\)/, (all, list) => {
    const ids = [...new Set([...list.match(/codex-shell-[a-z-]+/g), ...IDS])];
    return '[' + ids.map((i) => JSON.stringify(i)).join(', ') + '].includes(themeConfig.id)';
  });
  // 4) Copy compat CSS.
  for (const f of FILES) fs.copyFileSync(path.join(compatSrc, f), path.join(assets, f));
  fs.writeFileSync(injector, inj);
  if (ren) fs.writeFileSync(renderer, ren);
  check(injector); if (ren) check(renderer);
  console.log('HUAJUAN-COMPAT: installed for Dream Skin 1.5.19. Backup: ' + backupDir);
  console.log('Re-apply your theme from the Dream Skin tray menu to see the changes.');
} catch (e) {
  fs.writeFileSync(injector, snapshot.inj);
  if (snapshot.ren) fs.writeFileSync(renderer, snapshot.ren);
  die(e.message + ' (restored previous files)');
}
