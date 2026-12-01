#!/usr/bin/env python3
"""Normalise la numérotation des versets de bahjat-al-nazar.html.

Format cible : ﴿نص الآية رقم﴾ [سورة X]
- chiffres arabes ٠-٩
- numéro juste avant ﴾ (un espace avant)
- ۝ remplacé par le numéro
- [سورة X] toujours
- numéros / sourates manquants comblés par matching Coran + correctifs manuels.

DRY-RUN par défaut ; `--apply` pour écrire.
"""
import re
import json
import sys
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
BOOK = ROOT / 'bahjat-al-nazar.html'
HAFS_JSON = ROOT / 'input/quran_hafs.json'

DRY = '--apply' not in sys.argv

hafs = json.load(open(HAFS_JSON, encoding='utf-8'))

WEST = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
PERS = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '٠١٢٣٤٥٦٧٨٩')


def ar_digits(s: str) -> str:
    return s.translate(PERS).translate(WEST)


DIAC = '\u0640\u064B-\u065F\u0670\u06D6-\u06ED'
ALEF = 'أإآاٱٰ'


def skeleton(s: str) -> str:
    s = re.sub(r'[' + DIAC + ']', '', s)
    for a, b in [('ى', 'ي'), ('ة', 'ه'), ('ؤ', 'و'), ('ئ', 'ي'), ('ء', '')]:
        s = s.replace(a, b)
    for a in ALEF:
        s = s.replace(a, '')
    s = re.sub(r'[\s\u06D6-\u06ED\u06DF\u06E0\u06E2\u06E4-\u06E6\u06E8\u06EA-\u06EDۖۗۘۙۚۛ۝٠-٩0-9()﴿﴾]+', '', s)
    return s


INDEX = {}
for su in hafs:
    for v in su['verses']:
        words = [skeleton(w) for w in v['text'].split() if skeleton(w)]
        for w in set(words):
            INDEX.setdefault(w, []).append((su['id'], v['id'], words))


def find_verse(fragment: str):
    fsk = [skeleton(w) for w in fragment.split() if skeleton(w)]
    if not fsk:
        return None
    best_cands = None
    for w in fsk:
        if w in INDEX:
            c = INDEX[w]
            if best_cands is None or len(c) < len(best_cands):
                best_cands = c
                if len(c) <= 3:
                    break
    if not best_cands:
        return None
    results = []
    for su_id, v_id, words in best_cands:
        if len(fsk) > len(words):
            continue
        for i in range(len(words) - len(fsk) + 1):
            win = words[i:i + len(fsk)]
            hits = sum(1 for a, b in zip(win, fsk) if a == b)
            results.append((hits / len(fsk), su_id, v_id))
    if not results:
        return None
    results.sort(reverse=True)
    score, su_id, v_id = results[0]
    return (su_id, v_id) if score >= 0.8 else None


def surah_name(su_id: int) -> str:
    return hafs[su_id - 1]['name']


# ─── normalisation mécanique ───────────────────────────────────────────────
def mechanical(text: str) -> str:
    # 1. orphelin : ﴿TEXT ﴾ ﴿N﴾  →  ﴿TEXT N﴾
    text = re.sub(r'﴾\s*﴿\s*([٠-٩0-9۰-۹]+)\s*﴾', lambda m: ar_digits(m.group(1)) + '﴾', text)
    # 2. parasite de fermeture (﴿N﴾ suivi de [سورة ou . ou fin) → N﴾
    text = re.sub(r'﴿\s*([٠-٩0-9۰-۹]+)\s*﴾(?=\s*\[سورة|\s*\.|\s*$)', lambda m: ar_digits(m.group(1)) + '﴾', text)
    # 3. numéro inline (multi-versets) : ﴿N﴾ → N
    text = re.sub(r'﴿\s*([٠-٩0-9۰-۹]+)\s*﴾', lambda m: ar_digits(m.group(1)), text)
    # 4. parenthèses autour d'un numéro : (١٥) → ١٥
    text = re.sub(r'\(\s*([٠-٩0-9۰-۹]+)\s*\)', lambda m: ar_digits(m.group(1)), text)
    # 5. ۝ remplacé par le numéro qui suit (ou espace si absent)
    text = re.sub(r'\u06dd\s*([٠-٩0-9۰-۹]+)', lambda m: ' ' + ar_digits(m.group(1)), text)
    text = re.sub(r'\u06dd\s*(?=[﴾\s])', ' ', text)
    # 6. chiffres occidentaux/persans restants dans les citations → arabes
    def conv_cite(m):
        inner = m.group(1)
        return '﴿' + re.sub(r'[0-9۰-۹]+', lambda d: ar_digits(d.group(0)), inner) + '﴾'
    text = re.sub(r'﴿([^﴾]*?)﴾', conv_cite, text)
    # 7. espaces : supprimer l'espace avant ﴾ ; un seul espace avant le numéro final
    text = re.sub(r'\s+﴾', '﴾', text)
    text = re.sub(r'([^\s٠-٩])\s+([٠-٩]+)﴾', r'\1 \2﴾', text)
    return text


# ─── correctifs manuels (clé = sous-chaîne distinctive) ────────────────────
# (surah_id, verse_num) — num None = laisser le numéro déjà présent (multi-versets)
OVERRIDES = [
    ('اقْتَتَلُوا', 2, 253),          # البقرة 253 (l'OCR disait ١٠٢)
    ('أُوتِيَ كِتَابَهُ بِيَمِينِهِ', 84, None),   # الانشقاق 7-12 (multi)
    ('لَعَنَ الْكَافِرِينَ', 33, None), # الأحزاب 64-65 (multi)
    ('وُجُوهٌ يَوْمَئِذٍ نَّاضِرَةٌ', 75, 22),     # القيامة 22-23
    ('خَاتَمَ النَّبِيِّينَ', 33, 40),            # الأحزاب 40
    ('أَسْرَفُوا عَلَى أَنفُسِهِمْ', 39, None),    # الزمر 53
]


def resolve(text_part: str):
    """Retourne (surah_id, verse_num) pour un fragment, matching puis overrides."""
    t = text_part.strip()
    for key, su_id, v_id in OVERRIDES:
        if key in t:
            return (su_id, v_id)
    return find_verse(t)


def process_citation(inner: str, surah_ref: str):
    """Normalise une citation ﴿inner﴾ + [surah_ref]. Retourne (new_inner, new_surah_ref)."""
    s = inner.strip()
    # numéro(s) inline présents
    nums = re.findall(r'[٠-٩]+', s)
    has_num = bool(nums)
    # retirer le dernier numéro pour le texte (mais garder les numéros inline multi-versets)
    # -> on ne touche pas aux numéros inline ; on s'occupe seulement du numéro FINAL.
    mfinal = re.search(r'([٠-٩]+)\s*$', s)
    final_num = mfinal.group(1) if mfinal else None
    text_core = re.sub(r'[٠-٩]+\s*$', '', s).strip()
    text_core = text_core.rstrip('ۖۗۘۙۚۛ').strip()

    # sourate
    surah_id = None
    if surah_ref.strip():
        m = re.search(r'سورة\s*(.+)', surah_ref)
        if m:
            nm = m.group(1).strip()
            tsk = skeleton(nm)
            for su in hafs:
                if skeleton(su['name']) == tsk:
                    surah_id = su['id']
                    break
            if not surah_id:
                for su in hafs:
                    if len(su['name']) > 3 and (nm in su['name'] or su['name'] in nm):
                        surah_id = su['id']
                        break

    # correctifs manuels prioritaires
    override = None
    for key, su_id, v_id in OVERRIDES:
        if key in text_core:
            override = (su_id, v_id)
            break
    if override:
        osid, ovid = override
        surah_id = osid
        if ovid is not None:
            final_num = ar_digits(str(ovid))
    else:
        # matching si sourate ou numéro manquant
        if not surah_id or not final_num:
            resolved = resolve(text_core)
            if resolved:
                rsid, rvid = resolved
                if not surah_id:
                    surah_id = rsid
                if not final_num and rvid:
                    final_num = ar_digits(str(rvid))

    # reconstruction
    if final_num:
        new_inner = (text_core + ' ' + final_num).strip()
    else:
        new_inner = text_core
    new_surah = f' [سورة {surah_name(surah_id)}]' if surah_id else ''
    return new_inner, new_surah


def main():
    h = BOOK.read_text(encoding='utf-8')
    text = mechanical(h)

    # extraire le contenu texte (sans balises) pour traitement des citations
    # on opère sur le HTML complet : les citations arabes n'apparaissent pas dans les balises.
    out = []
    pos = 0
    pat = re.compile(r'﴿(.*?)﴾(\s*\[سورة[^\]]*\])?', re.S)
    changed = 0
    for m in pat.finditer(text):
        inner, surah = m.group(1), (m.group(2) or '')
        new_inner, new_surah = process_citation(inner, surah)
        out.append(text[pos:m.start()])
        out.append('﴿' + new_inner + '﴾' + new_surah)
        if (new_inner, new_surah) != (inner.strip(), surah):
            changed += 1
        pos = m.end()
    out.append(text[pos:])
    new = ''.join(out)

    print(f'Citations traitées : {len(pat.findall(text))}, modifiées : {changed}')

    if DRY:
        print('(DRY-RUN : aucune écriture)')
        # afficher un échantillon du résultat pour contrôle
        t = re.sub(r'<[^>]+>', ' ', new).replace('&nbsp;', ' ')
        for probe in ['اقْتَتَلُوا', 'مُعَذِّبِينَ حَتَّى', 'لَعَنَ الْكَافِرِينَ', 'أَسْرَفُوا عَلَى']:
            i = t.find(probe)
            if i >= 0:
                print(f'\n…{t[i-50:i+80]}…')
    else:
        BOOK.write_text(new, encoding='utf-8')
        print('→ écrit')


if __name__ == '__main__':
    main()
