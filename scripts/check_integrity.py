#!/usr/bin/env python3
"""Non-régression : vérifie qu'aucun contenu critique n'a été perdu ou cassé.

Vérifie :
  1. les pages critiques du manifest (existent, non vides, bon titre, bon honorifique) ;
  2. les liens requis du manifest ;
  3. que toutes les pages tarajim/N.html existent sans trou, ont un h1 non vide
     et portent un honorifique (رضي الله عنه/عنها ou رحمه الله) ;
  4. que tarajim/index.html référence chaque page numérotée.

Sortie 0 = OK, 1 = échec (bloque le commit/push via le hook git)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


def h1_of(path):
    p = ROOT / path
    if not p.exists():
        return None
    t = p.read_text(encoding='utf-8')
    m = re.search(r'<h1>(.*?)</h1>', t, re.S)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''


def read(path):
    p = ROOT / path
    return p.read_text(encoding='utf-8') if p.exists() else ''


# ─── 1. manifest : pages critiques ────────────────────────────────────────
manifest_path = ROOT / 'scripts' / 'integrity_manifest.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8'))

for cp in manifest.get('critical_pages', []):
    path = cp['path']
    title_kw = cp.get('title_contains', '')
    hon = cp.get('honorific', '')
    h1 = h1_of(path)
    if h1 is None:
        check(False, f'MANQUANT: {path} (fichier absent)')
        continue
    if not h1:
        check(False, f'VIDE: {path} (pas de <h1>)')
        continue
    if title_kw and title_kw not in h1:
        check(False, f'TITRE: {path} ne contient pas « {title_kw} »')
    if hon and hon not in h1:
        check(False, f'HONORIFIQUE: {path} ne contient pas « {hon} »')

# ─── 2. manifest : liens requis ────────────────────────────────────────────
for lk in manifest.get('required_links', []):
    frm, to = lk['from'], lk['to']
    check(to in read(frm), f'LIEN manquant: {frm} ne pointe pas vers « {to} »')

# ─── 3. pages tarajim numérotées : continuité + honorifiques ───────────────
tarajim_files = sorted(ROOT.glob('tarajim/[0-9]*.html'), key=lambda p: int(p.stem))
nums = [int(p.stem) for p in tarajim_files]
if nums:
    expected = set(range(1, max(nums) + 1))
    missing = sorted(expected - set(nums))
    check(not missing, f'TROU dans tarajim/: pages manquantes {missing}')

for p in tarajim_files:
    h1 = h1_of(p.relative_to(ROOT))
    if not h1:
        check(False, f'VIDE: {p.name} (pas de <h1>)')
    elif not re.search(r'رضي الله عنه|رضي الله عنها|رحمه الله', h1):
        check(False, f'HONORIFIQUE manquant: {p.name} → {h1[:60]}')

# ─── 4. l'index tarajim référence chaque page numérotée ───────────────────
idx = read('tarajim/index.html')
for n in nums:
    check(f'href="{n}.html"' in idx, f'LIEN manquant: tarajim/index.html ne référence pas {n}.html')

# ─── 5. étiquettes de l'index tarajim portent un honorifique ─────────────
for m in re.finditer(r'<span class="label">([^<]+)</span>', idx):
    label = m.group(1).strip()
    if not re.search(r'رضي الله عنه|رضي الله عنها|رحمه الله', label):
        check(False, f'HONORIFIQUE manquant dans l\'index: « {label} »')

# ─── résultat ──────────────────────────────────────────────────────────────
if errors:
    print('ÉCHEC de non-régression :')
    for e in errors:
        print('  -', e)
    sys.exit(1)

n_crit = len(manifest.get('critical_pages', []))
n_links = len(manifest.get('required_links', []))
print(f'OK — non-régression : {n_crit} pages critiques, {n_links} liens, {len(tarajim_files)} tarajim vérifiés.')
sys.exit(0)
