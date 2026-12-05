#!/usr/bin/env python3
"""Génère la catégorie « الفقه المالكي » à partir du شرح متن ابن عاشر
(المسك العاطر — الجزء الثاني : الطهارة والصلاة).

Découpage : un vers (بيت) à la fois, comme la tahawiyya. Chaque leçon = le vers
du متن (en gras) + la portion du شرح qui l'explique.

Auteur : الشيخ طاهر."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/المسك العاطر في شرح متن ابن عاشر - الطهارة والصلاة_ocr_deepseek.md')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')

SHEIKH = 'الشيخ طاهر'
BOOK_TITLE = 'المسك العاطر في شرح متن ابن عاشر'
BOOK_SUB = f'{SHEIKH} — الطهارة والصلاة'
BOOK_SLUG = 'al-misk-al-atir'
CATEGORY = ROOT / 'fiqh-maliki'
OUT = CATEGORY / BOOK_SLUG
OUT.mkdir(parents=True, exist_ok=True)
CATEGORY_URL = '/fiqh-maliki/'
BOOK_URL = f'/fiqh-maliki/{BOOK_SLUG}/'

lines = SRC.read_text(encoding='utf-8').splitlines()
if lines and lines[0].startswith('\ufeff'):
    lines[0] = lines[0][1:]

# ─── nettoyage ─────────────────────────────────────────────────────────────
def is_noise(s):
    s = s.strip()
    if not s:
        return True
    stripped = re.sub(r'<[^>]+>', ' ', s).replace('&nbsp;', ' ').strip()
    if not stripped:
        return True
    if re.match(r'^[0-9]+$', stripped):
        return True
    if 'المسك العاطر' in s or 'الطبعة الأولى' in s:
        return True
    if stripped == '---':
        return True
    if stripped in ('برهان', 'الواضح', 'برهان الواضح'):
        return True
    return False


def is_heading(s):
    s = s.strip()
    return bool(re.match(r'^#{1,4} ', s)) or bool(re.match(r'^<h[1-4][^>]*>', s))


def clean_heading(s):
    s = s.strip()
    s = re.sub(r'^#{1,4}\s*', '', s)
    s = re.sub(r'^<h[1-4][^>]*>\s*', '', s)
    s = re.sub(r'</?h[1-4][^>]*>\s*$', '', s)
    return s.strip()


def is_sharh_marker(s):
    s = s.strip()
    return s.startswith('**الشرح') or s.startswith('**الشَّرْح') or s.startswith('الشرح:') or s.startswith('الشَّرْحُ:')


def _strip(s):
    return ''.join(c for c in s if not (
        '\u064b' <= c <= '\u0652' or '\u0653' <= c <= '\u065f'
        or c == '\u0670' or '\u06d6' <= c <= '\u06ed' or c == '\u0640'))


def _norm(s):
    s = _strip(s)
    for a, b in [('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ء', 'ا'),
                 ('ؤ', 'و'), ('ئ', 'ي'), ('ى', 'ي'), ('ة', 'ه')]:
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


# diacritiques (harakat/tachkeel) à retirer de l'affichage du matn
DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)


def _norm_char(ch):
    o = ord(ch)
    if 0x064B <= o <= 0x0652 or 0x0653 <= o <= 0x065F or o == 0x0670 or 0x06D6 <= o <= 0x06ED or o == 0x0640:
        return ''
    if ch in ' \t\n\r':
        return ' '
    for a, b in [('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ء', 'ا'),
                 ('ؤ', 'و'), ('ئ', 'ي'), ('ى', 'ي'), ('ة', 'ه')]:
        if ch == a:
            return b
    return ch


def _build_norm_map(raw):
    """Construit le texte normalisé (espaces collapsés, strip) + le mapping
    norm_idx → raw_idx pour une découpe au caractère près."""
    norm = []
    rmap = []
    prev_space = False
    for i, ch in enumerate(raw):
        n = _norm_char(ch)
        if n == '':
            continue
        if n == ' ':
            if prev_space:
                continue
            prev_space = True
        else:
            prev_space = False
        norm.append(n)
        rmap.append(i)
    s = 0
    while s < len(norm) and norm[s] == ' ':
        s += 1
    e = len(norm)
    while e > s and norm[e - 1] == ' ':
        e -= 1
    return ''.join(norm[s:e]), rmap[s:e]


def strip_html(s):
    return re.sub(r'<[^>]+>', ' ', s)


def diacritic_ratio(s):
    s = strip_html(s).lstrip('>').lstrip('|').replace('&nbsp;', ' ').strip()
    if not s:
        return 0
    dia = sum(1 for c in s if 0x064B <= ord(c) <= 0x0652 or ord(c) == 0x0670)
    return dia / len(s)


def is_verse_line(s):
    """Vrai si la ligne est un vers (بيت) : deux hémistiches séparés, avec de
    l'arabe de part et d'autre du séparateur."""
    raw = s.strip()
    if re.match(r'^\([0-9]+\)', raw):  # note de bas de page
        return False
    stripped = raw.strip('|').strip()
    if not stripped or stripped in ('---', ':---', '---:', ':---:'):
        return False
    # &nbsp; entre deux hémistiches arabes
    if re.search(r'[\u0621-\u064a].*?&nbsp;.*?[\u0621-\u064a]', raw):
        return True
    # <br> entre deux hémistiches arabes (sur la même ligne)
    if re.search(r'[\u0621-\u064a]\s*<br\s*/?>\s*[\u0621-\u064a]', raw, re.I):
        return True
    # espaces multiples entre deux hémistiches arabes
    if re.search(r'[\u0621-\u064a].*?\s{3,}.*?[\u0621-\u064a]', raw):
        return True
    # « ... » (ellipse) entre deux hémistiches arabes (OCR des espaces)
    if re.search(r'[\u0621-\u064a][\u064b-\u0652\u0670]*\s+\.\.\.+\s*[\u0621-\u064a]', raw):
        return True
    # tableau markdown : | hémistiche 1 | hémistiche 2 |
    if raw.startswith('|') and raw.count('|') >= 3:
        cells = [c.strip() for c in raw.split('|')]
        if any(re.search(r'[\u0621-\u064a]', c) for c in cells):
            return True
    # pipe simple entre deux hémistiches arabes : « ... | ... »
    if raw.count('|') == 1:
        parts = raw.split('|')
        if len(parts) == 2 and all(re.search(r'[\u0621-\u064a]', p) for p in parts):
            return True
    # verset dont le 2e hémistiche est marqué par des points (OCR) : « ... ...... »
    if re.search(r'[\u0621-\u064a].*\.{4,}\s*$', raw):
        return True
    return False


def clean_verse(s):
    s = re.sub(r'<[^>]+>', ' ', s)   # retirer les balises HTML résiduelles
    s = s.replace('&nbsp;', ' ')
    s = s.replace('|', ' ')           # séparateur de tableau → espace
    s = re.sub(r'\s+', ' ', s).strip()
    s = s.lstrip('>').strip()
    return s


def clean_text(s):
    """Nettoie une ligne de شرح : retire les balises HTML résiduelles de l'OCR."""
    s = re.sub(r'<[^>]+>', ' ', s)
    s = s.replace('&nbsp;', ' ')
    s = re.sub(r'\s+', ' ', s).strip()
    s = s.lstrip('>|').strip()
    return s


# titres corrigés (certains « vers » sont en réalité des passages de شرح)
TITLE_OVERRIDES = {
    'السدل بدعة قبيح لا صلاح به ليس فيه سوى الإعراض عن سنن': 'حكم السدل في الصلاة',
}

# titres descriptifs (sans tachkeel), dans l'ordre de génération des leçons
TITLES = [
    'تعريف الحكم الشرعي', 'خطاب الوضع : الأسباب والشروط والموانع',
    'الأحكام التكليفية الخمسة', 'الواجب والمندوب', 'المكروه والحرام والمباح',
    'فرض العين وفرض الكفاية', 'ما تصح به الطهارة من الماء', 'الماء المتغير بالنجس',
    'التغير الملازم للماء', 'فرائض الوضوء السبعة', 'النية في الوضوء', 'أعضاء الوضوء',
    'حدود الوجه واليدين والرجلين', 'تخليل الأصابع وشعر الوجه', 'سنن الوضوء',
    'المضمضة والاستنشاق والاستنثار', 'فضائل الوضوء', 'تقليل الماء والتيامن',
    'السواك والبدء باليمين', 'مسح الرأس والتخليل', 'نواقض الوضوء',
    'الغائط والنوم والمذي والسكر', 'اللمس والقبلة', 'مس الذكر والشك في الحدث',
    'بداية الغسل', 'إعادة الوضوء عند مس الفرج', 'الاستبراء والاستنجاء', 'فروض الغسل',
    'دلك الجسم في الغسل', 'الوصل عند تعذر الدلك', 'سنن الغسل', 'مندوبات الغسل',
    'تقديم أعضاء الوضوء في الغسل', 'بداية الغسل (مكرر)', 'إعادة الوضوء عند مس الفرج (مكرر)',
    'موجبات الغسل', 'ما يمنع قبل الغسل', 'ما يمنع حتى الغسل', 'التيمم وسببه',
    'ما يستباح بالتيمم', 'التيمم للنفل والفرض', 'فروض التيمم', 'شروط التيمم',
    'وقت التيمم للمريض', 'مندوبات التيمم', 'نواقض التيمم', 'فرائض الصلاة',
    'سنن الصلاة', 'الجهر والسر في الصلاة', 'التشهد والجلوس', 'التسميع والتحميد',
    'حكم السنن للفذ والإمام', 'صفة السجود', 'الإنصات للإمام', 'السترة في الصلاة',
    'الصلاة على النبي في التشهد', 'الأذان', 'قصر الصلاة في السفر', 'شروط القصر',
    'التأمين بعد الفاتحة', 'التحميد والقنوت في الصبح', 'تسبيح الركوع والسجود',
    'عقد الأصابع في التشهد', 'تحريك السبابة في التشهد', 'هيئة الركوع والسجود',
    'هيئة الجلوس في الصلاة', 'قراءة المأموم ووضع اليدين', 'رفع اليدين عند الإحرام',
    'تطويل القراءة في الصبح والظهر', 'قراءة الوسطى', 'البسملة والتعوذ في الفرض',
    'حمل الشيء في الصلاة', 'التفكر المنافي للخشوع', 'العبث والالتفات',
    'التشبيك والتخصر وتغميض العين', 'الصلوات الخمس وصلاة الجنازة', 'فروض صلاة الجنازة',
    'غسل الميت ودفنه وكفنه', 'قضاء الصلاة', 'النوافل المؤكدة', 'الرواتب قبل وبعد الصلاة',
    'مبطلات الصلاة', 'إعادة الصلاة في الوقت', 'القهقة والأكل والشرب',
    'الزيادة في الصلاة', 'طول الفصل وفوات الموالاة', 'سجود السهو', 'أحكام سجود السهو',
    'السجود البعدي', 'السجود القبلي', 'حكم الشك في السهو', 'فرض الجمعة',
    'شروط الجمعة', 'السعي إلى الجمعة', 'سنن الجمعة', 'وجوب الجماعة في الجمعة',
    'إعادة الجمعة', 'شروط الإمام', 'شروط الإمام (تابع)', 'من تكره إمامته',
    'الإمامة في المسجد', 'موضع الإمام', 'من لا يصح إمامته', 'من تخفف إمامته',
    'اتباع المقتدي للإمام', 'إدراك الصلاة', 'إدراك الإمام راكعا أو ساجدا',
    'قضاء المسبوق', 'سهو المسبوق', 'سجود السهو للمسبوق', 'من لم يدرك الركعة',
    'بطلان صلاة المقتدي', 'الخروج من الجماعة', 'انفراد المأمومين',
]


def get_verse_title(verse):
    v = clean_verse(verse)
    return TITLE_OVERRIDES.get(v, v)


# ─── découpage en sections (titre → bloc) ─────────────────────────────────
# On repère les titres (headings) et les marqueurs شرح ; les vers d'une section
# sont les lignes « fortement vocalisées » entre son titre et son شرح.
sections = []   # {'title':..., 'verses':[...], 'sharh':[...]}
cur = {'title': 'المقدمة من الأصول', 'verses': [], 'sharh': [], 'in_sharh': False}
sections.append(cur)
started = False  # devient True au premier vers (المقدمة)

for ln in lines:
    s = ln.strip()
    if is_noise(s):
        continue
    if is_heading(s):
        title = clean_heading(s)
        if title in ('البرهان الواضح', 'في شرح متن ابن عاشر', 'البرهان الواضح في شرح متن ابن عاشر'):
            continue
        cur = {'title': title, 'verses': [], 'sharh': [], 'in_sharh': False}
        sections.append(cur)
        started = True
        continue
    if not started:
        if 'مُقَدِّمَةٌ مِنَ الْأُصُولِ' in s or 'مقدمة من الاصول' in _norm(s):
            started = True
        else:
            continue  # page de titre / auteur / intro (hors contenu)
    if is_sharh_marker(s):
        cur['in_sharh'] = True
        # garder le texte après « الشرح : »
        rest = re.sub(r'^\*{0,2}\s*(?:الشَّرْحُ|الشرح)\s*[:：]?\s*', '', s).strip()
        if rest:
            cur['sharh'].append(rest)
        continue
    if is_verse_line(s) and not cur['in_sharh']:
        cur['verses'].append(clean_verse(s))
    else:
        cur['sharh'].append(s)

# ─── associer le شرح à chaque vers (ancres multiples) ────────────────────
lessons = []


def _find_anchor(verse_norm, sharh_norm):
    """Position de l'ancre d'un vers dans le شرح normalisé.
    On privilégie les 2 premiers mots (début du vers = première sunna expliquée),
    puis les phrases de 3 puis 2 mots, puis les mots seuls."""
    words = [w for w in verse_norm.split(' ') if w]
    # 1) les 2 premiers mots du vers (souvent la première sunna du vers)
    if len(words) >= 2:
        phrase2 = ' '.join(words[:2])
        for cand in ('(' + phrase2, phrase2):
            p = sharh_norm.find(cand)
            if p >= 0:
                return p
    # 2) phrases de 3 puis 2 mots, puis mots seuls
    for k in (3, 2):
        for i in range(len(words) - k + 1):
            phrase = ' '.join(words[i:i + k])
            for cand in ('(' + phrase, phrase):
                p = sharh_norm.find(cand)
                if p >= 0:
                    return p
    for w in words:
        if len(w) <= 3:
            continue
        for cand in (w, w.lstrip('و')):
            if len(cand) > 3:
                p = sharh_norm.find(cand)
                if p >= 0:
                    return p
    return -1


for sec in sections:
    verses = sec['verses']
    sharh = sec['sharh']
    if not verses:
        continue
    raw_full = '\n'.join(sharh)
    norm_full, raw_map = _build_norm_map(raw_full)
    bounds = []
    for v in verses:
        b = _find_anchor(_norm(v), norm_full)
        # ancre corrigée : certains أبيات commencent par un mot court que la
        # recherche de phrases ne trouve pas (ex. « رَدًّا » = رِدًا).
        vn = _norm(v)
        if 'ردا وتسبيح' in vn:
            p = norm_full.find('(ردا')
            if p >= 0:
                b = p
        # reculer l'ancre au début de sa ligne si elle suit « بقوله »
        # (pour inclure la phrase d'intro « والثامنة عشرة ... بقوله: »)
        if b >= 0:
            raw_pos = raw_map[b] if b < len(raw_map) else len(raw_full)
            line_start = raw_full.rfind('\n', 0, raw_pos) + 1
            if 'بقوله' in raw_full[line_start:raw_pos]:
                j = b
                while j > 0 and raw_map[j - 1] >= line_start:
                    j -= 1
                b = j
        bounds.append(b)
    n = len(verses)
    for i, v in enumerate(verses):
        if i == 0:
            start = 0  # inclure l'intro de la section (« لما فرغ الناظم… »)
        else:
            start = bounds[i] if bounds[i] >= 0 else 0
        end = bounds[i + 1] if i + 1 < n and bounds[i + 1] > start else len(norm_full)
        if start >= end:
            seg_lines = []
        else:
            rs = raw_map[start]
            re_ = raw_map[end - 1] + 1 if end - 1 < len(raw_map) else len(raw_full)
            seg_lines = [ln for ln in raw_full[rs:re_].split('\n') if ln.strip()]
        lessons.append({'title': sec['title'], 'verse': v, 'sharh': seg_lines})


# ─── réassocier les notes de bas de page à la leçon de leur appel ─────────
# Dans l'OCR, les notes « (N) » sont souvent rejetées au bas de la page
# SUIVANTE, donc après le texte du verset suivant. On les rattache à la leçon
# qui contient l'appel « (N) » dans le texte principal (le matn).
_foot_def_re = re.compile(r'^\(([0-9]+)\)')

# 1) repérer les appels « (N) » du texte principal (hors notes elles-mêmes)
_marker_to_lesson = {}
for _li, _d in enumerate(lessons):
    for _line in _d['sharh']:
        if _foot_def_re.match(_line.strip()):
            continue
        for _m in re.finditer(r'\(([0-9]+)\)', _line):
            _marker_to_lesson[int(_m.group(1))] = _li

# 2) extraire les notes et les redistribuer dans leur leçon d'origine,
#    en dédoublonnant (les bornes peuvent se chevaucher sur une note).
_foots = []  # (numéro, ligne, leçon d'origine)
_seen_foots = set()
for _d in lessons:
    _kept = []
    for _line in _d['sharh']:
        _m = _foot_def_re.match(_line.strip())
        if _m:
            _key = (_m.group(1), _line.strip())
            if _key not in _seen_foots:
                _seen_foots.add(_key)
                _foots.append((int(_m.group(1)), _line, _d))
        else:
            _kept.append(_line)
    _d['sharh'] = _kept

for _num, _line, _orig in _foots:
    _target = lessons[_marker_to_lesson[_num]] if _num in _marker_to_lesson else _orig
    _target['sharh'].append(_line)


# ─── HTML ──────────────────────────────────────────────────────────────────
def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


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
      .matn { margin:1rem 0; padding:1rem 1.2rem; background:#f4eedd; border:1px solid var(--border);
        border-radius:10px; font-weight:700; color:var(--green-dark); text-align:center; font-size:1.1rem; }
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


def paragraphs(block):
    out = []
    buf = []
    for raw in block:
        s = clean_text(raw)
        if not s:
            continue
        s = H.escape(s)
        # notes de bas de page : les rendre plus petites/grises
        if re.match(r'^\([0-9]+\)', s):
            if buf:
                out.append('<p>' + ' '.join(buf) + '</p>')
                buf = []
            out.append(f'<p class="foot">{s}</p>')
        else:
            buf.append(s)
            if s.endswith(('.', '؟', '!')):
                out.append('<p>' + ' '.join(buf) + '</p>')
                buf = []
    if buf:
        out.append('<p>' + ' '.join(buf) + '</p>')
    return '\n'.join(out)


def lesson_page(d, prev, nxt, all_lessons):
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    verse_clean = d.get('lesson_title') or get_verse_title(d['verse'])
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(verse_clean[:60])} — {SHEIKH} — موقع الشيخ العربي التبّان</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}
    </style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
        <a href="/fiqh-maliki/">↑ الفقه المالكي</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:72px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(verse_clean)}</h1>
        <p class="sub">{H.escape(d["title"])} — شرح {SHEIKH} — متن ابن عاشر</p>
      </header>
      <div class="vnav">
        {prev_html}
        <a href="{BOOK_URL}">↑ {BOOK_TITLE}</a>
        {next_html}
      </div>
      <article>
        <div class="matn">{H.escape(strip_tashkeel(get_verse_title(d['verse'])))}</div>
{paragraphs(d["sharh"])}
      </article>
      <div class="vnav" style="position:static;">
        {prev_html}
        <a href="{BOOK_URL}">↑ {BOOK_TITLE}</a>
        {next_html}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def book_page(all_lessons):
    # regrouper par section (titre)
    groups = []
    for d in all_lessons:
        if not groups or groups[-1][0] != d['title']:
            groups.append([d['title'], [d]])
        else:
            groups[-1][1].append(d)
    html_parts = []
    for title, lst in groups:
        cards = '\n'.join(
            f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
            f'<span class="label">{H.escape(x.get("lesson_title") or get_verse_title(x["verse"]))}</span></a>'
            for x in lst)
        html_parts.append(f'<div class="section-title">{H.escape(title)} ({len(lst)})</div>\n<div class="topics">\n{cards}\n</div>')
    body = '\n'.join(html_parts)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{BOOK_TITLE} — {SHEIKH} — موقع الشيخ العربي التبّان</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}
    </style>
  </head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
        <a href="{CATEGORY_URL}">↑ الفقه المالكي</a>
      </nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{BOOK_TITLE}</h1>
        <p class="sub">{BOOK_SUB}</p>
      </header>
      {body}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def category_page():
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>الفقه المالكي — موقع الشيخ العربي التبّان</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}
    </style>
  </head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
      </nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>الفقه المالكي</h1>
        <p class="sub">كتب الفقه المالكي</p>
      </header>
      <div class="section-title">الكتب (1)</div>
      <div class="topics">
        <a class="card" href="{BOOK_SLUG}/"><span class="dot">١</span><span class="label">{BOOK_TITLE}<span class="sub">{BOOK_SUB}</span></span></a>
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


# ─── écriture ──────────────────────────────────────────────────────────────
import glob as _glob
for _f in _glob.glob(str(OUT / '[0-9]*.html')):
    Path(_f).unlink()
for i, d in enumerate(lessons):
    d['num'] = i + 1
    d['lesson_title'] = TITLES[i] if i < len(TITLES) else get_verse_title(d['verse'])

for i, d in enumerate(lessons):
    prev = lessons[i - 1] if i > 0 else None
    nxt = lessons[i + 1] if i < len(lessons) - 1 else None
    (OUT / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt, lessons), encoding='utf-8')

(OUT / 'index.html').write_text(book_page(lessons), encoding='utf-8')
(CATEGORY / 'index.html').write_text(category_page(), encoding='utf-8')

print(f'{len(lessons)} leçons écrites dans {OUT}')
print(f'{len(sections)} sections détectées')
for s in sections:
    print(f"  - {s['title']}: {len(s['verses'])} vers, {len(s['sharh'])} lignes de شرح")
