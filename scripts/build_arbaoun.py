#!/usr/bin/env python3
"""Génère deux catégories à partir du شرح الأربعين النووية (parties 1 et 2) :

  1. التراجم (tarajim/) — une leçon par ترجمة (biographie).
  2. شروح السنة (shuruh-assunnah/) — une leçon = texte du hadith + شرح.

  Sources : الأربعون النووية 1.docx.txt (hadiths 1-4) + الأربعون النووية 2.docx.txt
  (hadiths 5-31). Liens croisés شرح ↔ تراجم des روات."""
import re
import html as H
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SOURCES = [
    Path('/media/malek/DONNEES/pydev/ocr/data_out/الأربعون النووية 1.docx.txt'),
    Path('/media/malek/DONNEES/pydev/ocr/data_out/الأربعون النووية 2.docx.txt'),
    Path('/media/malek/DONNEES/pydev/ocr/data_out/nawai 42 Tarek déc 2026 yasmin.docx.md'),
]
TARAJIM_DIR = ROOT / 'tarajim'
CATEGORY_DIR = ROOT / 'shuruh-assunnah'
BOOK_DIR = ROOT / 'shuruh-assunnah' / 'arbaoun-nawawiyya'
SHURUH_DIR = BOOK_DIR / 'sharh-tariq'
TARAJIM_DIR.mkdir(parents=True, exist_ok=True)
SHURUH_DIR.mkdir(parents=True, exist_ok=True)

# Auteur du شرح (d'autres chouyoukh pourront être ajoutés plus tard)
SHEIKH = 'الشيخ طارق'
CATEGORY_TITLE = 'شروح و متون السنة'
BOOK_TITLE = 'شروح الأربعين النووية'
SHARH_TITLE = 'شرح الشيخ طارق'
CATEGORY_URL = '/shuruh-assunnah/'
BOOK_URL = '/shuruh-assunnah/arbaoun-nawawiyya/'
SHARH_URL = '/shuruh-assunnah/arbaoun-nawawiyya/sharh-tariq/'

# ─── تصويبات (corrections) — le texte corrigé est rendu en gras ──────────
CORRECTIONS = [
    ('جمع كتابه بإشارة من إسحاق بن راهويه', 'جمع البخاري صحيحه بإشارة من إسحاق بن راهويه'),
    ('وقالوا ما هي إلا حياتنا الدنيا نموت ونحيا وما يهلكنا إلا الدهر',
     'وَقَالُواْ مَا هِيَ إِلَّا حَيَاتُنَا ٱلدُّنۡيَا نَمُوتُ وَنَحۡيَا وَمَا يُهۡلِكُنَآ إِلَّا ٱلدَّهۡرُ'),
    ('أَنَّ ٱللَّهَ مَعَ ٱلۡمُتَّقِينَ ١٩٤', 'وَٱعۡلَمُوٓاْ أَنَّ ٱللَّهَ مَعَ ٱلۡمُتَّقِينَ ١٩٤'),
    ('الأشهر الحرم، وهي ذو القَعدة وذو الحجة والمحرم ورجب',
     'الأشهر الحرم، وهي ذو القَعدة وذو الحجة والمحرم ورجب. أما أشهر الحج فهي: شوال، ذو القعدة، عشر ليال من ذي الحجة'),
]

# lignes sources à retirer (phrases inachevées / artefacts OCR)
DROP_LINES = {
    'والعلامات الكبرى هي عشرة علامات، لم يحصل منها شيء، وهي:',
}


def _strip(s):
    return ''.join(c for c in s if not (
        '\u064b' <= c <= '\u0652' or '\u0653' <= c <= '\u065f'
        or c == '\u0670' or '\u06d6' <= c <= '\u06ed' or c == '\u0640'))


def _norm(s):
    s = _strip(s)
    for a, b in [('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ء', 'ا'),
                 ('ؤ', 'و'), ('ئ', 'ي'), ('ى', 'ي'), ('ة', 'ه')]:
        s = s.replace(a, b)
    return s


def apply_corrections(text):
    """Applique les تصويبات ; matching insensible aux diacritiques (ordre des
    harakat/shaddu) pour fiabiliser le remplacement dans le texte arabe."""
    for old, new in CORRECTIONS:
        if old in text:
            text = text.replace(old, '\x01' + new + '\x02')
            continue
        n_text = _norm(text)
        n_old = _norm(old)
        idx = n_text.find(n_old)
        if idx == -1:
            continue
        raw_positions = [i for i, ch in enumerate(text) if _norm(ch)]
        start = raw_positions[idx]
        end_idx = idx + len(n_old) - 1
        end = raw_positions[end_idx] + 1 if end_idx < len(raw_positions) else len(text)
        text = text[:start] + '\x01' + new + '\x02' + text[end:]
    return text

# ─── Ordinaux arabes 1 → 42 ────────────────────────────────────────────────
ORD = {
    'الأول': 1, 'الثاني': 2, 'الثالث': 3, 'الرابع': 4, 'الخامس': 5,
    'السادس': 6, 'السابع': 7, 'الثامن': 8, 'التاسع': 9, 'العاشر': 10,
    'الحادي عشر': 11, 'الثاني عشر': 12, 'الثالث عشر': 13, 'الرابع عشر': 14,
    'الخامس عشر': 15, 'السادس عشر': 16, 'السابع عشر': 17, 'الثامن عشر': 18,
    'التاسع عشر': 19, 'العشرون': 20, 'الحادي والعشرون': 21, 'الثاني والعشرون': 22,
    'الثالث والعشرون': 23, 'الرابع والعشرون': 24, 'الخامس والعشرون': 25,
    'السادس والعشرون': 26, 'السابع والعشرون': 27, 'الثامن والعشرون': 28,
    'التاسع والعشرون': 29, 'الثلاثون': 30, 'الحادي والثلاثون': 31,
    'الثاني والثلاثون': 32, 'الثالث والثلاثون': 33, 'الرابع والثلاثون': 34,
    'الخامس والثلاثون': 35, 'السادس والثلاثون': 36, 'السابع والثلاثون': 37,
    'الثامن والثلاثون': 38, 'التاسع والثلاثون': 39, 'الأربعون': 40,
    'الحادي والأربعون': 41, 'الثاني والأربعون': 42,
}
ORD_WORDS = {v: k for k, v in ORD.items()}

# ─── Sous-titres des شروح (phrase clé du hadith) ──────────────────────────
SHARH_SUB = {
    1: '«إنما الأعمال بالنيات» — عن عمر بن الخطاب',
    2: 'حديث جبريل — الإسلام والإيمان والإحسان — عن عمر',
    3: '«بني الإسلام على خمس» — عن عبد الله بن عمر',
    4: '«إن أحدكم يُجمع خلقه في بطن أمه» — عن عبد الله بن مسعود',
    5: '«من أحدث في أمرنا هذا ما ليس منه فهو رد» — عن عائشة',
    6: '«إن الحلال بيّن وإن الحرام بيّن» — عن النعمان بن بشير',
    7: '«الدين النصيحة» — عن تميم الداري',
    8: '«أمرت أن أقاتل الناس حتى يشهدوا أن لا إله إلا الله» — عن ابن عمر',
    9: '«ما نهيتكم عنه فاجتنبوه» — عن أبي هريرة',
    10: '«إن الله طيب لا يقبل إلا طيبًا» — عن أبي هريرة',
    11: '«دع ما يريبك إلى ما لا يريبك» — عن الحسن بن علي',
    12: '«من حسن إسلام المرء تركه ما لا يعنيه» — عن أبي هريرة',
    13: '«لا يؤمن أحدكم حتى يحب لأخيه ما يحب لنفسه» — عن أنس',
    14: '«لا يحل دم امرئ مسلم إلا بإحدى ثلاث» — عن ابن مسعود',
    15: '«من كان يؤمن بالله واليوم الآخر فليقل خيرًا أو ليصمت» — عن أبي هريرة',
    16: '«لا تغضب» — عن أبي هريرة',
    17: '«إن الله كتب الإحسان على كل شيء» — عن شداد بن أوس',
    18: '«اتق الله حيثما كنت وأتبع السيئة الحسنة تمحها» — عن أبي ذر ومعاذ',
    19: '«احفظ الله يحفظك» — عن ابن عباس',
    20: '«إذا لم تستح فاصنع ما شئت» — عن أبي مسعود',
    21: '«قل آمنت بالله ثم استقم» — عن سفيان الثقفي',
    22: '«أرأيت إذا صليت المكتوبات وصمت رمضان» — عن جابر',
    23: '«الطهور شطر الإيمان» — عن الحارث بن عاصم',
    24: '«يا عبادي إني حرمت الظلم على نفسي» — عن أبي ذر',
    25: '«ذهب أهل الدثور بالأجور» — عن أبي ذر',
    26: '«كل سلامى من الناس عليه صدقة» — عن أبي هريرة',
    27: '«البر حسن الخلق والإثم ما حاك في صدرك» — عن النواس ووابصة',
    28: '«أوصيكم بتقوى الله والسمع والطاعة» — عن العرباض بن سارية',
    29: '«أخبرني بعمل يدخلني الجنة» — عن معاذ',
    30: '«إن الله فرض فرائض فلا تضيعوها» — عن أبي ثعلبة',
    31: '«ازهد في الدنيا يحبك الله» — عن سهل بن سعد',
    32: '«لا ضرر ولا ضرار» — عن أبي سعيد الخدري',
    33: '«البينة على المدعي واليمين على من أنكر» — عن ابن عباس',
    34: '«من رأى منكم منكرًا فليغيره» — عن أبي سعيد الخدري',
    35: '«لا تحاسدوا ولا تباغضوا» — عن أبي هريرة',
    36: '«من نفس عن مؤمن كربة» — عن أبي هريرة',
    37: '«إن الله كتب الحسنات والسيئات» — حديث قدسي عن ابن عباس',
    38: '«من عادى لي وليًا فقد آذنته بالحرب» — حديث قدسي عن أبي هريرة',
    39: '«إن الله تجاوز عن أمتي الخطأ والنسيان» — عن ابن عباس',
    40: '«كن في الدنيا كأنك غريب» — عن ابن عمر',
    41: '«لا يؤمن أحدكم حتى يكون هواه تبعًا لما جئت به» — عن عبد الله بن عمرو',
    42: '«يا ابن آدم إنك ما دعوتني ورجوتني» — حديث قدسي عن أنس',
}

# ─── تراجم : clé → libellé + ordre d'affichage ────────────────────────────
TARAJIM_LABEL = {
    'nawawi': 'الإمام النووي',
    'omar': 'عمر بن الخطاب',
    'abdullah-ibn-omar': 'عبد الله بن عمر',
    'abdullah-ibn-masud': 'عبد الله بن مسعود',
    'bukhari': 'الإمام البخاري',
    'muslim': 'الإمام مسلم',
    'aisha': 'عائشة أم المؤمنين',
    'numan-ibn-bashir': 'النعمان بن بشير',
    'tamim-al-dari': 'تميم الداري',
    'abu-hurayra': 'أبو هريرة',
    'hasan-ibn-ali': 'الحسن بن علي',
    'anas-ibn-malik': 'أنس بن مالك',
    'shaddad-ibn-aws': 'شداد بن أوس',
    'abu-dharr': 'أبو ذر',
    'muadh-ibn-jabal': 'معاذ بن جبل',
    'abdullah-ibn-abbas': 'عبد الله بن عباس',
    'abu-masud': 'أبو مسعود',
    'sufyan-al-thaqafi': 'سفيان بن عبد الله الثقفي',
    'jabir-ibn-abdullah': 'جابر بن عبد الله',
    'harith': 'الحارث بن عاصم',
    'nawwas-ibn-saman': 'النواس بن سمعان',
    'wabisa-ibn-mabad': 'وابصة بن معبد',
    'irbad-ibn-sariya': 'العرباض بن سارية',
    'abu-thalaba': 'أبو ثعلبة',
    'sahl-ibn-sad': 'سهل بن سعد',
    'abu-said-al-khudri': 'أبو سعيد الخدري',
}

# ordre d'affichage des تراجم (ordre du livre)
TARAJIM_ORDER = [
    'nawawi', 'omar', 'bukhari', 'muslim',
    'abdullah-ibn-omar', 'abdullah-ibn-masud',
    'aisha', 'numan-ibn-bashir', 'tamim-al-dari', 'abu-hurayra',
    'hasan-ibn-ali', 'anas-ibn-malik', 'shaddad-ibn-aws',
    'abu-dharr', 'muadh-ibn-jabal', 'abdullah-ibn-abbas', 'abu-masud',
    'sufyan-al-thaqafi', 'jabir-ibn-abdullah', 'harith',
    'nawwas-ibn-saman', 'wabisa-ibn-mabad', 'irbad-ibn-sariya',
    'abu-thalaba', 'sahl-ibn-sad', 'abu-said-al-khudri',
]


def tarjama_key(heading):
    if 'عبد الله بن عمر' in heading:
        return 'abdullah-ibn-omar'
    if 'عبد الله بن مسعود' in heading:
        return 'abdullah-ibn-masud'
    if 'عبد الله بن عباس' in heading:
        return 'abdullah-ibn-abbas'
    if 'النووي' in heading:
        return 'nawawi'
    if 'البخاري' in heading:
        return 'bukhari'
    if 'أبي مسعود' in heading:
        return 'abu-masud'
    if 'مسلم' in heading:
        return 'muslim'
    if 'عمر' in heading:
        return 'omar'
    if 'عائشة' in heading:
        return 'aisha'
    if 'النعمان' in heading:
        return 'numan-ibn-bashir'
    if 'تميم' in heading:
        return 'tamim-al-dari'
    if 'هريرة' in heading:
        return 'abu-hurayra'
    if 'الحسن' in heading:
        return 'hasan-ibn-ali'
    if 'أنس' in heading:
        return 'anas-ibn-malik'
    if 'شداد' in heading:
        return 'shaddad-ibn-aws'
    if 'أبي ذر' in heading or 'ذر' in heading:
        return 'abu-dharr'
    if 'معاذ' in heading:
        return 'muadh-ibn-jabal'
    if 'سفيان' in heading:
        return 'sufyan-al-thaqafi'
    if 'جابر' in heading:
        return 'jabir-ibn-abdullah'
    if 'الحارث' in heading:
        return 'harith'
    if 'النواس' in heading:
        return 'nawwas-ibn-saman'
    if 'وابصة' in heading:
        return 'wabisa-ibn-mabad'
    if 'العرباض' in heading:
        return 'irbad-ibn-sariya'
    if 'ثعلبة' in heading:
        return 'abu-thalaba'
    if 'سهل' in heading:
        return 'sahl-ibn-sad'
    if 'الخدري' in heading:
        return 'abu-said-al-khudri'
    return None


# hadith → تراجم de ses روات (clés)
SHARH_TO_TARAJIM = {
    1: ['omar', 'bukhari', 'muslim'],
    2: ['omar'],
    3: ['abdullah-ibn-omar'],
    4: ['abdullah-ibn-masud'],
    5: ['aisha'],
    6: ['numan-ibn-bashir'],
    7: ['tamim-al-dari'],
    8: ['abdullah-ibn-omar'],
    9: ['abu-hurayra'],
    10: ['abu-hurayra'],
    11: ['hasan-ibn-ali'],
    12: ['abu-hurayra'],
    13: ['anas-ibn-malik'],
    14: ['abdullah-ibn-masud'],
    15: ['abu-hurayra'],
    16: ['abu-hurayra'],
    17: ['shaddad-ibn-aws'],
    18: ['abu-dharr', 'muadh-ibn-jabal'],
    19: ['abdullah-ibn-abbas'],
    20: ['abu-masud'],
    21: ['sufyan-al-thaqafi'],
    22: ['jabir-ibn-abdullah'],
    23: ['harith'],
    24: ['abu-dharr'],
    25: ['abu-dharr'],
    26: ['abu-hurayra'],
    27: ['nawwas-ibn-saman', 'wabisa-ibn-mabad'],
    28: ['irbad-ibn-sariya'],
    29: ['muadh-ibn-jabal'],
    30: ['abu-thalaba'],
    31: ['sahl-ibn-sad'],
    32: ['abu-said-al-khudri'],
    33: ['abdullah-ibn-abbas'],
    34: ['abu-said-al-khudri'],
    35: ['abu-hurayra'],
    36: ['abu-hurayra'],
    37: ['abdullah-ibn-abbas'],
    38: ['abu-hurayra'],
    39: ['abdullah-ibn-abbas'],
    40: ['abdullah-ibn-omar'],
    41: [],
    42: ['anas-ibn-malik'],
}

# ─── Lecture et découpage en sections ──────────────────────────────────────
def classify(s):
    s = s.strip()
    if s.startswith('ترجمة '):
        return ('tarjama', s)
    if s.startswith('الباعث على تصنيف'):
        return ('intro', s)
    m = re.match(r'^شرح الحديث (.+)$', s)
    if m:
        return ('sharh', m.group(1).strip())
    m = re.match(r'^الحديث (.+)$', s)
    if m:
        return ('hadith', m.group(1).strip())
    # ordinal seul (matn des hadiths dont l'en-tête « الحديث » a été perdu)
    if norm_ord(s) in ORD:
        return ('hadith', s)
    return (None, s)


def norm_ord(w):
    """Normalise l'ordinal : « شرح الحديث العشرين » (génitif) → « العشرون » ;
    et retire le tachkeel (« العِشرون » → « العشرون »)."""
    return re.sub(r'ين$', 'ون', _strip(w).strip())


sections = []
for src in SOURCES:
    lines = src.read_text(encoding='utf-8').splitlines()
    if lines and lines[0].startswith('\ufeff'):
        lines[0] = lines[0][1:]
    i, n = 0, len(lines)
    while i < n:
        t, payload = classify(lines[i])
        if t:
            j = i + 1
            while j < n:
                t2, _ = classify(lines[j])
                if t2:
                    break
                j += 1
            sections.append({'type': t, 'payload': payload, 'body': lines[i + 1:j]})
            i = j
        else:
            i += 1

tarajim = {}
hadiths = {}
shuruh = {}
intro = None
for sec in sections:
    t = sec['type']
    if t == 'tarjama':
        key = tarjama_key(sec['payload'])
        if key and key not in tarajim:  # garder la première occurrence
            tarajim[key] = {'heading': sec['payload'], 'body': sec['body']}
    elif t == 'intro':
        if intro is None:
            intro = sec['body']
    elif t == 'hadith':
        num = ORD.get(norm_ord(sec['payload']))
        if num and num not in hadiths:
            hadiths[num] = sec['body']
    elif t == 'sharh':
        num = ORD.get(norm_ord(sec['payload']))
        if num and num not in shuruh:
            shuruh[num] = sec['body']


def clean_title(heading):
    return re.sub(r'رحمه الله تعالى', 'رحمه الله', heading).strip()


# leçons التراجم
tj_lessons = []
for key in TARAJIM_ORDER:
    if key not in tarajim:
        continue
    tj_lessons.append({
        'key': key,
        'title': clean_title(tarajim[key]['heading']),
        'label': TARAJIM_LABEL.get(key, tarajim[key]['heading']),
        'body': tarajim[key]['body'],
    })
for idx, d in enumerate(tj_lessons, start=1):
    d['num'] = idx

# leçons شروح السنة : 1 = مقدمة, puis شرح hadiths 1..N
sh_lessons = []
if intro is not None:
    sh_lessons.append({
        'num': 1, 'title': f'الباعث على تصنيف النووي للأربعين — {SHEIKH}',
        'label': f'مقدمة — الباعث على تصنيف الأربعين — {SHEIKH}',
        'matn': None, 'body': intro,
    })
for hadith_num in sorted(hadiths):
    seq = len(sh_lessons) + 1
    word = ORD_WORDS.get(hadith_num, str(hadith_num))
    sh_lessons.append({
        'num': seq, 'hadith': hadith_num,
        'title': f'شرح الحديث {word} — {SHEIKH}',
        'label': f'شرح الحديث {word} — {SHEIKH}',
        'sub': SHARH_SUB.get(hadith_num, ''),
        'matn': hadiths.get(hadith_num, []),
        'body': shuruh.get(hadith_num, []),
    })

# index hadith_num → numéro séquentiel de la leçon شرح
hadith_to_lesson = {d['hadith']: d['num'] for d in sh_lessons if 'hadith' in d}
# clé ترجمة → numéros séquentiels des leçons شرح
TARAJIM_TO_SHARH = {}
for hnum, keys in SHARH_TO_TARAJIM.items():
    lesson_num = hadith_to_lesson.get(hnum)
    if not lesson_num:
        continue
    for k in keys:
        TARAJIM_TO_SHARH.setdefault(k, []).append(lesson_num)

# ─── Rendu HTML ────────────────────────────────────────────────────────────
def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def paragraphs(block, cls=None):
    out = []
    for raw in block:
        s = raw.strip()
        if not s:
            continue
        if s in DROP_LINES:
            continue
        s = apply_corrections(s)
        s = H.escape(s)
        s = s.replace('\x01', '<b class="corr">').replace('\x02', '</b>')
        # gras markdown **...** → <b>...</b>
        s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
        if s.startswith('•') or s.startswith('◦'):
            out.append(f'<p class="bullet">{s}</p>')
        elif cls:
            out.append(f'<p class="{cls}">{s}</p>')
        else:
            out.append(f'<p>{s}</p>')
    return '\n'.join(out)


CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52;
        --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%,#f3ead5 0%,var(--cream) 46%);
        color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2; }
      .frame { max-width:820px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; gap:.75rem; padding-bottom:.8rem;
        border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color:var(--gold); }
      header { text-align:center; margin-bottom:1.4rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.4rem,4vw,1.9rem); font-weight:700; color:var(--green-dark); line-height:1.7; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap;
        padding:.6rem .8rem; margin-bottom:1.2rem; border:1px solid var(--border); border-radius:10px;
        background:var(--card); position:sticky; top:0; z-index:10; }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none;
        background:var(--green); color:#fff; border-radius:8px; }
      .vnav a:hover { background:var(--green-dark); }
      .vnav a.disabled { background:#c9c0a8; pointer-events:none; }
      article { font-size:1.08rem; text-align:justify; }
      article p { margin:.5rem 0; }
      article p.bullet { margin-inline-start:1.4rem; }
      article b.corr { color:#b3261e; background:#fff1cd; padding:0 .2em; border-radius:3px; }
      .matn { margin:1rem 0; padding:1rem 1.2rem; background:#f4eedd; border:1px solid var(--border);
        border-radius:10px; font-weight:600; color:var(--green-dark); }
      .matn p { margin:.3rem 0; }
      .related { margin-top:2rem; padding:1rem 1.2rem; border-top:2px solid var(--border); }
      .related .rt { font-weight:700; color:var(--gold); margin-bottom:.6rem; }
      .related a { display:inline-block; margin:.2rem .4rem; padding:.3rem .8rem; background:var(--card);
        border:1px solid var(--border); border-radius:8px; text-decoration:none; color:var(--green-dark); }
      .related a:hover { border-color:var(--gold); }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold);
        display:flex; align-items:center; gap:.6rem; }
      .section-title::after { content:''; flex:1; height:1px; background:var(--border); }
      .topics { display:grid; gap:.8rem; }
      .card { display:flex; align-items:center; gap:.8rem; padding:.9rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; min-width:2.3rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; padding:0 .4rem; }
      .card .label { font-size:1rem; font-weight:600; }
      .card .sub { display:block; font-size:.8rem; font-weight:400; color:#7a6f58; }
"""


def page(title, sub, content, crumbs):
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(title)} — موقع الشيخ العربي التبّان</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}
    </style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">{crumbs}</nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(title)}</h1>
        {f'<p class="sub">{H.escape(sub)}</p>' if sub else ''}
      </header>
      {content}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def related_links(items):
    if not items:
        return ''
    links = '\n'.join(f'<a href="{H.escape(h)}">{H.escape(t)}</a>' for h, t in items)
    return f'<div class="related"><div class="rt">ذات صلة</div>{links}</div>'


# ─── Écriture des leçons de التراجم ────────────────────────────────────────
for d in tj_lessons:
    prev = tj_lessons[d['num'] - 2] if d['num'] > 1 else None
    nxt = tj_lessons[d['num']] if d['num'] < len(tj_lessons) else None
    crumbs = '<a href="/">→ الرئيسية</a><a href="/tarajim/">↑ التراجم</a>'
    rel = []
    if d['key'] == 'nawawi':
        rel.append((BOOK_URL, BOOK_TITLE))
    for sn in TARAJIM_TO_SHARH.get(d['key'], []):
        lesson = next(x for x in sh_lessons if x['num'] == sn)
        rel.append((f'{SHARH_URL}{sn}.html', lesson['label']))
    content = f'<article>\n{paragraphs(d["body"])}\n</article>\n{related_links(rel)}'
    nav = f'''<div class="vnav">
{'<a href="%d.html">← السابق</a>' % prev['num'] if prev else '<a class="disabled">← السابق</a>'}
<a href="/tarajim/">↑ التراجم</a>
{'<a href="%d.html">التالي →</a>' % nxt['num'] if nxt else '<a class="disabled">التالي →</a>'}
</div>'''
    html = page(d['title'], f'الترجمة {ar(d["num"])} من {ar(len(tj_lessons))}',
                nav + content, crumbs)
    (TARAJIM_DIR / f'{d["num"]}.html').write_text(html, encoding='utf-8')

# ─── Écriture des leçons de شروح السنة ─────────────────────────────────────
for d in sh_lessons:
    prev = sh_lessons[d['num'] - 2] if d['num'] > 1 else None
    nxt = sh_lessons[d['num']] if d['num'] < len(sh_lessons) else None
    crumbs = f'<a href="/">→ الرئيسية</a><a href="{CATEGORY_URL}">↑ {CATEGORY_TITLE}</a>'
    rel = []
    if 'hadith' in d:
        for key in SHARH_TO_TARAJIM.get(d['hadith'], []):
            tj = next(x for x in tj_lessons if x['key'] == key)
            rel.append((f'/tarajim/{tj["num"]}.html', tj['label']))
    matn_html = ''
    if d.get('matn'):
        matn_html = f'<div class="matn">{paragraphs(d["matn"])}</div>'
    content = f'<article>\n{matn_html}\n{paragraphs(d["body"])}\n</article>\n{related_links(rel)}'
    nav = f'''<div class="vnav">
{'<a href="%d.html">← السابق</a>' % prev['num'] if prev else '<a class="disabled">← السابق</a>'}
<a href="{SHARH_URL}">↑ {SHARH_TITLE}</a>
{'<a href="%d.html">التالي →</a>' % nxt['num'] if nxt else '<a class="disabled">التالي →</a>'}
</div>'''
    html = page(d['title'], d.get('sub', ''), nav + content, crumbs)
    (SHURUH_DIR / f'{d["num"]}.html').write_text(html, encoding='utf-8')


# ─── Pages d'index des catégories ──────────────────────────────────────────
def category_index(cat_dir, cat_title, cat_sub, items, back_href, back_label):
    cards = []
    for x in items:
        sub = x.get('sub')
        sub_html = f'<span class="sub">{H.escape(sub)}</span>' if sub else ''
        cards.append(
            f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
            f'<span class="label">{H.escape(x["label"])}{sub_html}</span></a>')
    cards = '\n'.join(cards)
    crumbs = f'<a href="/">→ الرئيسية</a><a href="{back_href}">{back_label} ←</a>'
    content = f'<div class="section-title">{cat_title} ({len(items)})</div>\n<div class="topics">\n{cards}\n</div>'
    html = page(cat_title, cat_sub, content, crumbs)
    (cat_dir / 'index.html').write_text(html, encoding='utf-8')


category_index(TARAJIM_DIR, 'التراجم', 'تراجم الأعلام والصحابة', tj_lessons, '/mushaf', 'مصحف ورش')

# Sharh index (شرح الشيخ طارق) — liste les leçons
category_index(SHURUH_DIR, SHARH_TITLE, BOOK_TITLE, sh_lessons, BOOK_URL, BOOK_TITLE)


def _sublevel_index(dir, title, section, card_html, back_href, back_label):
    crumbs = f'<a href="/">→ الرئيسية</a><a href="{back_href}">{back_label} ←</a>'
    content = f'<div class="section-title">{section} (1)</div>\n<div class="topics">\n{card_html}\n</div>'
    html = page(title, section, content, crumbs)
    (dir / 'index.html').write_text(html, encoding='utf-8')


# Book index (شروح الأربعين النووية) — liste le sharh
_sublevel_index(BOOK_DIR, BOOK_TITLE, 'الشروح',
                f'<a class="card" href="sharh-tariq/"><span class="dot">١</span><span class="label">{SHARH_TITLE}<span class="sub">{SHEIKH}</span></span></a>',
                CATEGORY_URL, CATEGORY_TITLE)

# NB : l'index de catégorie (shuruh-assunnah/index.html) est maintenu à la main
# (il liste aussi الموطأ et الأدب المفرد) — ne pas le régénérer ici.

print(f'{len(tj_lessons)} ترجمة + index → {TARAJIM_DIR}')
print(f'{len(sh_lessons)} شروح + index → {SHURUH_DIR}')
