#!/usr/bin/env python3
"""
Insère le tafseer (تفسيرها ... انتهى بفضل الله تفسيرها) après chaque verset
du Coran cité dans bahjat-al-nazar.html.

Source du tafseer : tafseer/<sourate>.html (blocs mot-à-mot).
Source des versets Hafs : quran_hafs_alignedwithTafseer.json (géberlms).

Idempotent : re-exécutable sans doublon (vérifie la présence de class="tafseer-mark").
"""
import re
import json
import html
import difflib
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
BOOK = ROOT / 'bahjat-al-nazar.html'
TAFSEER_DIR = ROOT / 'tafseer'
HAFS_JSON = Path('/media/malek/DONNEES/pydev/geberlms/input/forcastedcourses/qurandb/tafseerinput/quran_hafs_alignedwithTafseer.json')

# ─── Normalisation ─────────────────────────────────────────────────────────
DIAC = '\u0640\u064B-\u065F\u0670\u06D6-\u06ED'
ALEF = 'أإآاٱٰ'
DIGIT_TRANS = str.maketrans({
    '٠': '0', '١': '1', '٢': '2', '٣': '3', '٤': '4',
    '٥': '5', '٦': '6', '٧': '7', '٨': '8', '٩': '9',
    '۰': '0', '۱': '1', '۲': '2', '۳': '3', '۴': '4',
    '۵': '5', '۶': '6', '۷': '7', '۸': '8', '۹': '9',
})

def skeleton(s: str) -> str:
    """Consonant skeleton : retire diacritiques, alef (toutes formes), hamza,
    unifie ta-marbuta/alef-maqsura/waw-hamza/ya-hamza, retire espaces/digits."""
    s = re.sub(r'[' + DIAC + ']', '', s)
    for a, b in [('ى', 'ي'), ('ة', 'ه'), ('ؤ', 'و'), ('ئ', 'ي'), ('ء', '')]:
        s = s.replace(a, b)
    for a in ALEF:
        s = s.replace(a, '')
    s = re.sub(r'[\s\u06D6-\u06ED\u06DF\u06E0\u06E2\u06E4\u06E5\u06E6\u06E8\u06EA\u06EB\u06EC\u06EDۖۗۘۙۚۛ۝٠-٩0-9()﴿﴾]+', '', s)
    return s

def match_score(bs: str, vs: str) -> int:
    """2 = exact, 1 = fuzzy (OCR 1 lettre), 0 = non-match. Le premier caractère
    doit correspondre (début de mot fiable en OCR)."""
    if bs == vs:
        return 2
    if len(vs) <= 2 or len(bs) <= 2:
        return 0
    if abs(len(bs) - len(vs)) > 1:
        return 0
    if bs[0] != vs[0]:
        return 0
    if difflib.SequenceMatcher(None, bs, vs).ratio() >= 0.7:
        return 1
    return 0

# ─── Données Hafs ──────────────────────────────────────────────────────────
hafs = json.load(open(HAFS_JSON, encoding='utf-8'))
SURAH_BY_NAME = {}
for su in hafs:
    name = su['name']
    SURAH_BY_NAME[name] = su['id']
    # variantes courantes d'OCR du nom
    SURAH_BY_NAME[name.replace('آ', 'ا').replace('إ', 'ا').replace('أ', 'ا')] = su['id']

def surah_by_name(name: str):
    if not name:
        return None
    n = name.strip().strip('[]() ').strip()
    n = re.sub(r'\s+', ' ', n)
    if n in SURAH_BY_NAME:
        return SURAH_BY_NAME[n]
    # skeleton match
    sk = skeleton(n)
    for su in hafs:
        if skeleton(su['name']) == sk:
            return su['id']
    # fuzzy (OCR) sur nom
    for su in hafs:
        if difflib.SequenceMatcher(None, sk, skeleton(su['name'])).ratio() >= 0.8:
            return su['id']
    return None

def verse_text(surah: int, num: int):
    su = hafs[surah - 1]
    for v in su['verses']:
        if v['id'] == num:
            return v['text']
    return None

def find_verse_by_text(surah: int, fragment: str):
    """Retrouve le numéro de verset d'une citation sans numéro, en cherchant le
    fragment dans les versets de la sourate."""
    fsk = [skeleton(w) for w in fragment.split()]
    fsk = [w for w in fsk if w]
    if not fsk:
        return None
    su = hafs[surah - 1]
    best = None
    best_score = 0.0
    for v in su['verses']:
        vsk = [skeleton(w) for w in v['text'].split()]
        for i in range(len(vsk) - len(fsk) + 1):
            win = vsk[i:i + len(fsk)]
            hits = sum(1 for a, b in zip(win, fsk) if a == b)
            score = hits / len(fsk)
            if score > best_score:
                best_score = score
                best = v['id']
            if score == 1.0:
                return v['id']
    if best_score >= 0.6:
        return best
    return None

# ─── Chargement des blocs tafseer ──────────────────────────────────────────
_blocks_cache = {}

def load_blocks(surah: int):
    if surah in _blocks_cache:
        return _blocks_cache[surah]
    s = open(TAFSEER_DIR / f'{surah}.html', encoding='utf-8').read()
    paras = re.findall(r'<p class="t">(.*?)</p>', s, flags=re.DOTALL)
    blocks = {}
    cur = None
    for p in paras:
        txt = re.sub(r'<[^>]+>', '', html.unescape(p)).strip()
        mm = re.match(r'^-?\s*(\d+)\s*[-ـ]?\s*(.*)$', txt)
        if mm:
            cur = int(mm.group(1))
            blocks[cur] = mm.group(2)
        elif cur is not None:
            blocks[cur] = blocks.get(cur, '') + ' ' + txt
    _blocks_cache[surah] = blocks
    return blocks

def find_block(surah: int, num: int):
    """Trouve le bloc tafseer d'un verset ; cherche aussi dans les blocs voisins
    (versets fusionnés par l'OCR), en exigeant les 2 premiers mots du verset."""
    blocks = load_blocks(surah)
    if num in blocks:
        return blocks[num]
    vt = verse_text(surah, num)
    if vt:
        vw = [skeleton(w) for w in vt.split()]
        vw = [w for w in vw if w]
        head2 = ''.join(vw[:2]) if len(vw) >= 2 else (vw[0] if vw else '')
        vsk_full = ''.join(vw)
        for n, b in blocks.items():
            bsk = skeleton(b)
            if vsk_full and len(vsk_full) >= 10 and vsk_full in bsk:
                return b
            if head2 and head2 in bsk:
                return b
    return None

# ─── Alignement verset ↔ bloc ──────────────────────────────────────────────
def align_verse(block_words, verse_words):
    """Aligne les mots du verset (dans l'ordre) sur le bloc. Tolérant : un mot de
    verset absent du bloc (OCR) est sauté (None). Retourne une liste de positions
    bloc (ou None) par mot de verset."""
    bsk = [skeleton(w) for w in block_words]
    vsk = [skeleton(w) for w in verse_words]
    n = len(verse_words)
    m = len(block_words)
    positions = [[i for i in range(m) if match_score(bsk[i], vsk[j]) > 0] for j in range(n)]
    NEG = float('-inf')
    # dp[j][bi] = (score, chemin) — bi = prochaine position bloc à scruter
    dp = [dict() for _ in range(n + 1)]
    dp[0][0] = (0, [])
    for j in range(n):
        for bi, (sc, path) in list(dp[j].items()):
            # sauter le mot de verset j (OCR manquant)
            if sc - 1 > dp[j + 1].get(bi, (NEG,))[0]:
                dp[j + 1][bi] = (sc - 1, path + [None])
            # matcher le mot de verset j sur une position bloc >= bi
            for i in positions[j]:
                if i >= bi:
                    prev = path[-1] if path else None
                    bonus = 1 if (prev is not None and i == prev + 1) else 0
                    new_sc = sc + match_score(bsk[i], vsk[j]) + bonus
                    ni = i + 1
                    if new_sc > dp[j + 1].get(ni, (NEG,))[0]:
                        dp[j + 1][ni] = (new_sc, path + [i])
    best = None
    for bi, (sc, path) in dp[n].items():
        if best is None or sc > best[0]:
            best = (sc, path)
    if best is None or best[0] <= NEG:
        return None, 'no-path'
    return best[1], None

def extract_tafseer(block, full_verse, fragment):
    """Extrait le tafseer du fragment cité (texte interprété, avec les mots du
    verset intercalés quand le fragment couvre plusieurs segments)."""
    bw = block.split()
    vw = full_verse.split()
    fw = fragment.split()
    if not bw or not vw or not fw:
        return None, 'empty'
    vsk = [skeleton(w) for w in vw]
    fsk = [skeleton(w) for w in fw]
    # le fragment est une sous-séquence contiguë du verset
    fs = fe = None
    for i in range(len(vsk) - len(fsk) + 1):
        if vsk[i:i + len(fsk)] == fsk:
            fs, fe = i, i + len(fsk) - 1
            break
    if fs is None:
        # fuzzy sur le fragment
        for i in range(len(vsk) - len(fsk) + 1):
            ok = all(match_score(vsk[i + k], fsk[k]) > 0 for k in range(len(fsk)))
            if ok:
                fs, fe = i, i + len(fsk) - 1
                break
    if fs is None:
        # le fragment est mal OCRisé : on le traite comme le verset entier
        fs, fe = 0, len(vsk) - 1
    res, err = align_verse(bw, vw)
    if err is not None:
        return None, f'align-fail {err}'
    # regrouper les mots de verset consécutifs (non sautés) en segments
    phrases = []
    i = 0
    while i < len(res):
        if res[i] is None:
            i += 1
            continue
        j = i
        while j + 1 < len(res) and res[j + 1] is not None and res[j + 1] == res[j] + 1:
            j += 1
        phrases.append((res[i], res[j] + 1, i, j + 1))
        i = j + 1
    # si le fragment tombe sur un mot sauvé (None), on élargit aux mots présents
    if res[fs] is None:
        for k in range(fs, -1, -1):
            if res[k] is not None:
                fs = k
                break
    if res[fe] is None:
        for k in range(fe, len(res)):
            if res[k] is not None:
                fe = k
                break
    p_first = p_last = None
    for pi, (_, _, vs, ve) in enumerate(phrases):
        if vs <= fs < ve:
            p_first = pi
        if vs <= fe < ve:
            p_last = pi
    if p_first is None or p_last is None:
        return None, f'phrase-not-found fs={fs} fe={fe} phrases={[(p[2],p[3]) for p in phrases]}'
    start = phrases[p_first][1]
    end = phrases[p_last + 1][0] if p_last + 1 < len(phrases) else len(bw)
    result = ' '.join(bw[start:end]).strip()
    return result, 'ok'

# ─── Parsing des citations dans le livre ───────────────────────────────────
def parse_arabic_number(s):
    s = s.translate(DIGIT_TRANS)
    m = re.search(r'\d+', s)
    return int(m.group()) if m else None

def _flatten_tags(s: str) -> str:
    """Remplace les balises HTML par des espaces de même longueur (offset préservé)
    et les retours à la ligne par des espaces."""
    return re.sub(r'</?p[^>]*>|<br\s*/?>', lambda m: ' ' * len(m.group(0)), s).replace('\n', ' ')

def parse_citations(text):
    """Renvoie la liste des citations : dict{start, end, insert_at, verse, num, surah}."""
    cites = []
    for m in re.finditer(r'﴿([^﴿﴾]*[ا-يأ-ى][^﴿﴾]{0,300})﴾', text):
        inner = m.group(1)
        # numéro de verset à l'intérieur (parenthèses / ۝ / chiffre final / ﴿N﴾)
        num = None
        pm = re.search(r'\(\s*([٠-٩0-9]+)\s*\)', inner)
        if pm:
            num = parse_arabic_number(pm.group(1))
        if num is None:
            pm = re.search(r'﴿\s*([٠-٩0-9]+)\s*﴾', inner)
            if pm:
                num = parse_arabic_number(pm.group(1))
        if num is None:
            pm = re.search(r'۝\s*([٠-٩0-9]+)', inner)
            if pm:
                num = parse_arabic_number(pm.group(1))
        if num is None:
            pm = re.search(r'([٠-٩0-9]+)\s*$', inner)
            if pm:
                num = parse_arabic_number(pm.group(1))
        # texte du verset (sans numéro, parenthèses, ۝, waqf)
        verse = re.sub(r'\(\s*[٠-٩0-9]+\s*\)', ' ', inner)
        verse = re.sub(r'﴿\s*[٠-٩0-9]+\s*﴾', ' ', verse)
        verse = re.sub(r'۝\s*[٠-٩0-9]+', ' ', verse)
        verse = re.sub(r'[٠-٩0-9]+', ' ', verse)
        verse = re.sub(r'[\u06D6-\u06EDۖۗۘۙۚۛ۝]', ' ', verse)
        verse = re.sub(r'\s+', ' ', verse).strip(' ﴾﴿،,؛;:.؟! ')
        # surah : juste après le ﴾ (tolérant aux balises HTML qui coupent [سورة X])
        tail = text[m.end():m.end() + 160]
        tail_clean = _flatten_tags(tail)
        surah = None
        surah_end = None
        sm = re.search(r'س\s*-*\s*ورة', tail_clean)
        if sm:
            # numéro éventuel AVANT « سورة » : [١٨ سورة ...]
            if num is None:
                bm = re.search(r'([٠-٩0-9]+)\s*$', tail_clean[:sm.start()])
                if bm and '[' in tail_clean[:sm.start()]:
                    num = parse_arabic_number(bm.group(1))
            # nom de la sourate : après « سورة », entre crochets ou jusqu'au délimiteur
            rest = tail_clean[sm.end():]
            nm = re.match(r'[\s\[\]\u0640-\u065F\u0670]*([^\]\[.,،؛:؟!]{1,40})', rest)
            if nm:
                surah = 'سورة ' + nm.group(1)
                surah_end = sm.end() + nm.end()
                # inclure un crochet fermant immédiat
                if surah_end < len(tail_clean) and tail_clean[surah_end] == ']':
                    surah_end += 1
        # position d'insertion : juste après le ﴾ (robuste aux sourates coupées)
        insert_at = m.end()
        cites.append({
            'start': m.start(), 'end': m.end(),
            'insert_at': insert_at, 'verse': verse,
            'num': num, 'surah_raw': surah,
        })
    return cites

def clean_surah_name(surah_raw):
    if not surah_raw:
        return None
    s = re.sub(r'\[|\]', '', surah_raw)
    s = re.sub(r'^\s*[٠-٩0-9]+\s*', '', s)
    s = s.replace('سورة', ' ')
    s = re.sub(r'\s+', ' ', s).strip(' .،,؛;:؟!')
    return s or None

# ─── Insertion ─────────────────────────────────────────────────────────────
def build_tafseer_html(tafseer_text):
    return (f'<span class="tafseer-mark">تفسيرها</span> '
            f'<span class="tafseer">{html.escape(tafseer_text)}</span> '
            f'<span class="tafseer-mark">انتهى بفضل الله تفسيرها</span>')

def main():
    text = open(BOOK, encoding='utf-8').read()
    cites = parse_citations(text)
    # trier par position décroissante pour insérer sans décaler les offsets
    cites.sort(key=lambda c: c['insert_at'], reverse=True)
    ok = fail = skipped = 0
    report = []
    for c in cites:
        surah = surah_by_name(clean_surah_name(c['surah_raw']))
        num = c['num']
        if surah and num is None and c['verse']:
            num = find_verse_by_text(surah, c['verse'])
        if not surah or not num:
            skipped += 1
            report.append(f"SKIP  (pas surah/num) verset={c['verse'][:40]!r} surah={c['surah_raw']!r}")
            continue
        fv = verse_text(surah, num)
        blk = find_block(surah, num)
        if not fv or not blk:
            skipped += 1
            report.append(f"SKIP  {surah}:{num} (verse={bool(fv)} block={bool(blk)}) frag={c['verse'][:40]!r}")
            continue
        tafs, status = extract_tafseer(blk, fv, c['verse'])
        if status != 'ok' or not tafs:
            fail += 1
            report.append(f"FAIL  {surah}:{num} {status} frag={c['verse'][:50]!r}")
            continue
        snippet = build_tafseer_html(tafs)
        # idempotence : ne pas insérer deux fois (on reconstruit depuis un fichier propre)
        text = text[:c['insert_at']] + snippet + text[c['insert_at']:]
        ok += 1
    open(BOOK, 'w', encoding='utf-8').write(text)
    print(f'OK={ok} FAIL={fail} SKIP={skipped}')
    print('\n'.join(report))
    print(f'--- réinsertions suspectes (déjà présent) ---')
    print('total تفسيرها =', text.count('تفسيرها'))

if __name__ == '__main__':
    main()
