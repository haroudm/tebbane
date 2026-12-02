#!/usr/bin/env python3
"""Audit incrémental de la correctitude des versets du site tahawiyya.

Compare chaque extrait « ﴿ … ﴾ » des leçons avec la référence
`input/quran_hafs.json`. Les versets doivent être des copies (exactes ou
fragments) de la référence. Sauvegarde l'avancement dans
`scripts/tahawiyya_audit_progress.json`.

Usage :
  python3 scripts/audit_tahawiyya.py            # lot courant (reprend l'état)
  python3 scripts/audit_tahawiyya.py --start 1 --count 5   # lot explicite
  python3 scripts/audit_tahawiyya.py --all      # tout (sans état)
"""
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
TAHAWIYYA = ROOT / 'tahawiyya'
REF_JSON = ROOT / 'input' / 'quran_hafs.json'
PROGRESS = ROOT / 'scripts' / 'tahawiyya_audit_progress.json'

DIAC = re.compile(r'[\u064B-\u065F\u0670\u06D6-\u06ED\u0640\u0610-\u061A]')
FOOTER = 'رب اغفر لي ولوالدي'  # pied de page standard du site (à ignorer)

def norm(s: str) -> str:
    s = s.replace('ء', '')          # hamza isolée
    s = s.replace('ٓا', '')         # maddah + alif (petit alif écrit en alif plein)
    s = DIAC.sub('', s)
    for a, b in [('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'),
                 ('ؤ', 'و'), ('ئ', 'ي'), ('ى', 'ي'), ('ة', 'ه')]:
        s = s.replace(a, b)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def load_reference():
    q = json.loads(REF_JSON.read_text(encoding='utf-8'))
    verses = []          # (surah, ayah, gid, text, norm)
    norm_map = {}        # norm -> list of (surah, ayah)
    ayah_cnt = {}
    for s in q:
        ayah_cnt[s['id']] = 0
        for v in s['verses']:
            ayah_cnt[s['id']] += 1
            n = norm(v['text'])
            verses.append((s['id'], ayah_cnt[s['id']], v['id'], v['text'], n))
            norm_map.setdefault(n, []).append((s['id'], ayah_cnt[s['id']]))
    return verses, norm_map


def _w_sim(a, b):
    """Similarité de mots : égal, ou diff d'1 caractère (alif/hamza)."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    return SequenceMatcher(None, a, b).ratio() >= 0.85


def _is_subsequence(n, rn):
    """Les mots de n apparaissent dans l'ordre dans rn (tolérance légère)."""
    nw, rw = n.split(), rn.split()
    if not nw:
        return False
    i = 0
    for w in rw:
        if i < len(nw) and _w_sim(w, nw[i]):
            i += 1
            if i == len(nw):
                return True
    return False


def classify(n, norm_map, verses):
    """Retourne (status, détails) pour un texte normalisé n."""
    if not n:
        return ('EMPTY', '')
    if n in norm_map:
        s, a = norm_map[n][0]
        return ('EXACT', f'{s}:{a}')
    # fragment : mots de n présents dans l'ordre dans un verset
    frags = [(s, a, rn) for (s, a, _g, _t, rn) in verses if _is_subsequence(n, rn)]
    if frags:
        s, a, rn = min(frags, key=lambda x: len(x[2]))
        return ('FRAGMENT', f'{s}:{a}')
    # n contient un verset complet
    contains = [(s, a, rn) for (s, a, _g, _t, rn) in verses if _is_subsequence(rn, n) and len(rn.split()) >= 3]
    if contains:
        s, a, rn = max(contains, key=lambda x: len(x[2]))
        return ('CONTAINS', f'{s}:{a}')
    # sinon : plus proche correspondance floue
    best = max(verses, key=lambda v: SequenceMatcher(None, n, v[4]).ratio())
    ratio = SequenceMatcher(None, n, best[4]).ratio()
    return ('MISMATCH', f'~{best[0]}:{best[1]} ({ratio:.0%})')


def audit_page(num, verses, norm_map):
    f = TAHAWIYYA / f'{num}.html'
    if not f.exists():
        return None
    html = f.read_text(encoding='utf-8')
    # exclure le menu déroulant <select>…</select> (titres des autres leçons)
    html = re.sub(r'<select\b.*?</select>', '', html, flags=re.DOTALL)
    spans = re.findall(r'﴿(.*?)﴾', html)
    findings = []
    for sp in spans:
        n = norm(sp)
        if not n or n == FOOTER or FOOTER in n:
            continue  # pied de page standard
        status, detail = classify(n, norm_map, verses)
        findings.append({'text': sp.strip(), 'norm': n, 'status': status, 'detail': detail})
    return findings


def main():
    verses, norm_map = load_reference()

    args = sys.argv[1:]
    start = 1
    count = 5
    do_all = '--all' in args
    if '--start' in args:
        start = int(args[args.index('--start') + 1])
    if '--count' in args:
        count = int(args[args.index('--count') + 1])

    if do_all:
        pages = sorted(int(p.stem) for p in TAHAWIYYA.glob('[0-9]*.html'))
    else:
        pages = list(range(start, start + count))

    results = {}
    for num in pages:
        findings = audit_page(num, verses, norm_map)
        results[str(num)] = findings if findings is not None else None

    # état d'avancement
    state = {
        'audited_pages': sorted(int(k) for k in results if results[k] is not None),
        'next_page': max([int(k) for k in results if results[k] is not None], default=0) + 1,
        'results': {k: v for k, v in results.items() if v is not None},
    }
    PROGRESS.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')

    # rapport
    for num in pages:
        f = results.get(str(num))
        if f is None:
            print(f'== tahawiyya/{num} : introuvable ==')
            continue
        print(f'\n== tahawiyya/{num} ({len(f)} versets) ==')
        for i, x in enumerate(f, 1):
            tag = {'EXACT': 'OK ', 'FRAGMENT': '◐ ', 'CONTAINS': '◑ ', 'MISMATCH': '!! ', 'EMPTY': '·  '}[x['status']]
            print(f"  {i}. [{tag} {x['status']:9s}] {x['text'][:70]}  →  {x['detail']}")


if __name__ == '__main__':
    main()
