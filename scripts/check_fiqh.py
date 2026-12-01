#!/usr/bin/env python3
"""Contrôle de complétude du découpage « الفقه المالكي » (شرح متن ابن عاشر).

Compare les mots (normalisés, sans diacritiques) du source markdown à ceux des
leçons générées, pour détecter tout contenu perdu lors de l'extraction."""
import re
import glob
from collections import Counter
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/المسك العاطر في شرح متن ابن عاشر - الطهارة والصلاة_ocr_deepseek.md')
OUT_DIR = Path('/media/malek/DONNEES/pydev/tebbane/fiqh-maliki')


def strip_html(s):
    return re.sub(r'<[^>]+>', ' ', s)


def normalize(s):
    s = strip_html(s)
    s = s.replace('&nbsp;', ' ')
    s = ''.join(c for c in s if not (
        '\u064b' <= c <= '\u0652' or '\u0653' <= c <= '\u065f'
        or c == '\u0670' or '\u06d6' <= c <= '\u06ed' or c == '\u0640'))
    for a, b in [('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ء', 'ا'),
                 ('ؤ', 'و'), ('ئ', 'ي'), ('ى', 'ي'), ('ة', 'ه')]:
        s = s.replace(a, b)
    return s


def words(s):
    return re.findall(r'[\u0621-\u064a]+', normalize(s))


def is_noise_line(s):
    s = s.strip()
    if not s:
        return True
    if re.match(r'^[0-9]+$', s):
        return True
    if 'المسك العاطري' in s or 'الطبعة الأولى' in s:
        return True
    if s.startswith('---'):
        return True
    return False


# ─── contenu source ────────────────────────────────────────────────────────
src_lines = SRC.read_text(encoding='utf-8').splitlines()
src_text_parts = []
for ln in src_lines:
    if is_noise_line(ln):
        continue
    src_text_parts.append(ln)
src_text = '\n'.join(src_text_parts)
src_counter = Counter(words(src_text))

# ─── contenu généré ────────────────────────────────────────────────────────
out_parts = []
for f in sorted(glob.glob(str(OUT_DIR / '[0-9]*.html')), key=lambda x: int(re.sub(r'\D', '', x))):
    html = open(f, encoding='utf-8').read()
    # extraire le vers (h1) + le شرح (article)
    m = re.search(r'<h1>(.*?)</h1>.*?<article>(.*?)</article>', html, re.S)
    if m:
        out_parts.append(m.group(1))
        out_parts.append(m.group(2))
out_text = '\n'.join(out_parts)
out_counter = Counter(words(out_text))

# ─── comparaison ───────────────────────────────────────────────────────────
print(f"mots source : {sum(src_counter.values())} (uniques {len(src_counter)})")
print(f"mots générés : {sum(out_counter.values())} (uniques {len(out_counter)})")

missing = []
for w, c in src_counter.items():
    o = out_counter.get(w, 0)
    if o < c:
        missing.append((w, c, o, c - o))

missing.sort(key=lambda x: -x[3])
print(f"\nmots manquants (source > généré) : {len(missing)}")
for w, c, o, d in missing[:80]:
    print(f"  {w}: source={c} généré={o} manque={d}")
