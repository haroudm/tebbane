#!/usr/bin/env python3
"""Génère « الدرر السنية في شرح العشماوية » (الفقه المالكي) — une leçon par
unité du matn. Auteur : الشيخ طاهر. Matn sans tachkeel, sharh conservé."""
import re
import html as H
import glob as _glob
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/الدرر السنية في شرح العشماوية - كتاب-1_ocr_deepseek.md')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'fiqh-maliki' / 'ad-durar-as-saniyya'
OUT.mkdir(parents=True, exist_ok=True)

SHEIKH = 'الشيخ طاهر'
BOOK_TITLE = 'الدرر السنية في شرح العشماوية'
CATEGORY = 'الفقه المالكي'
CATEGORY_URL = '/fiqh-maliki/'
BOOK_URL = '/fiqh-maliki/ad-durar-as-saniyya/'

DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)


def _norm(s):
    s = strip_tashkeel(s)
    for a, b in [('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ء', 'ا'),
                 ('ؤ', 'و'), ('ئ', 'ي'), ('ى', 'ي'), ('ة', 'ه')]:
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


# ─── leçons : (ancre dans le matn, titre descriptif) ──────────────────────
# l'ancre est le début du matn de chaque leçon (normalisé sans diacritiques)
LESSONS = [
    ('سألني بعض الأصدقاء', 'مقدمة العشماوية'),
    ('اعلم وفقك الله تعالى أن نواقض', 'النواقض قسمان: أحداث وأسباب'),
    ('فأما الأحداث', 'الأحداث الخمسة'),
    ('وأما أسباب الحدث', 'النوم وأقسامه'),
    ('ومن الأسباب التي تنقض', 'زوال العقل'),
    ('وينتقض الوضوء بالردة', 'الردة والشك في الحدث'),
    ('بمس الذكر المتصل', 'مس الذكر وأقسامه'),
    ('ولا ينتقض الوضوء بمس', 'ما لا ينقض الوضوء'),
    ('اعلم وفقك الله تعالى أن الماء', 'الماء قسمان'),
    ('غير المخلوط', 'الماء المطلق الطهور'),
    ('وأما المخلوط إذا تغير', 'الماء المتغير بالنجس'),
    ('إن كان الطاهر مما يمكن', 'الطاهر الذي يمكن الاحتراز منه'),
    ('مما لا يمكن', 'الطاهر الذي لا يمكن الاحتراز منه'),
    ('فأما فرائض الوضوء فسبعة', 'فرائض الوضوء السبعة'),
    ('فهذه سبعة لكن', 'تخليل اللحية والأصابع'),
    ('غسل اليدين أولا', 'سنن الوضوء'),
    ('ترتيب فرائضه', 'فضائل الوضوء'),
    ('فأما فرائضه فخمسة', 'فرائض الغسل الخمسة'),
    ('وأما سننه فأربعة', 'سنن الغسل'),
    ('وأما فضائله فستة', 'فضائل الغسل'),
    ('فأما الفرائض فأربعة', 'فرائض التيمم'),
    ('الصعيد الطاهر', 'الصعيد الطاهر'),
    ('وأما فضائله أيضا', 'سنن التيمم وفضائله'),
    ('فأما شروط وجوبها فخمسة', 'شروط وجوب الصلاة'),
    ('وأما شروط صحتها فستة', 'شروط صحة الصلاة'),
    ('فأما فرائض الصلاة فثلاثة عشر', 'فرائض الصلاة وسننها'),
    ('رفع اليدين', 'فضائل الصلاة والقنوت'),
    ('والتشهد', 'التشهد والصلاة على النبي'),
    ('وأما مكروهات الصلاة', 'مكروهات الصلاة'),
    ('ويستحب للمكلف', 'النوافل قبل الصلوات وبعدها'),
    ('وكذلك يستحب الضحى', 'الضحى والتراويح والشفع والوتر'),
    ('وتفسد الصلاة بالضحك', 'مفسدات الصلاة'),
    ('بزيادة أربع ركعات', 'زيادة الركعات وسجود المسبوق'),
    ('وسجود السهو سجدتان', 'سجود السهو'),
    ('الساهي في صلاته', 'أقسام الساهي'),
    ('من لم يدر ما صلى', 'من شك في صلاته'),
    ('ومن شروط الإمامة', 'شروط الإمامة'),
    ('وتكره إمامة', 'ما تكره فيه الإمامة'),
    ('وتجوز إمامة', 'ما تجوز فيه الإمامة'),
    ('ولا يشترط في حق الإمام', 'نية الإمامة'),
    ('ويستحب تقديم السلطان', 'ترتيب الأولوية في الإمامة'),
    ('وصلاة الجمعة فرض', 'صلاة الجمعة فرض على الأعيان'),
    ('فأما شروط وجوبها فسبعة', 'شروط وجوب الجمعة'),
    ('وأما أركانها فخمسة', 'أركان الجمعة'),
    ('وأما آداب الجمعة', 'آداب الجمعة'),
    ('وأما الأعذار', 'أعذار التخلف عن الجمعة'),
    ('وصلاة الجنازة فرض', 'صلاة الجنازة وأركانها'),
    ('يدعو بما تيسر', 'الدعاء للميت'),
    ('تقول ذلك بإثر كل تكبيرة', 'الدعاء بعد التكبيرة الرابعة'),
    ('وصوم رمضان فريضة', 'صوم رمضان فريضة وثبوته'),
    ('ويبيت الصيام', 'تبييت النية وتمام الصيام'),
    ('ومن السنة تعجيل الفطر', 'تعجيل الفطر وتأخير السحور'),
    ('ولا يصام يوم الشك', 'يوم الشك'),
    ('ولا يفطر من ذرعه قيء', 'ما لا يفطر الصائم'),
    ('ومن شروط صحة الصوم', 'شروط صحة الصوم'),
    ('والكفارة', 'الكفارة'),
    ('وما وصل من غير الفم', 'ما وصل إلى الحلق'),
    ('ويجوز للصائم السواك', 'السواك والمضمضة للصائم'),
    ('والحامل إذا خافت', 'الحامل والمرضع والشيخ الهرم'),
    ('ويستحب صوم يوم عرفة', 'صوم التطوع'),
    ('وكذلك كره', 'مكروهات الصوم'),
    ('ومقدمات الجماع مكروهة', 'مقدمات الجماع'),
    ('وقيام رمضان مستحب', 'قيام رمضان'),
]


def clean_content(raw):
    s = re.sub(r'<br\s*/?>', '\n', raw)
    s = re.sub(r'</p>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = H.unescape(s)
    s = s.replace('\xa0', ' ')
    paras = [re.sub(r'\s+', ' ', p).strip() for p in s.split('\n')]
    return [p for p in paras if p]


# ─── lecture + extraction du matn (phrases entre parenthèses) ─────────────
lines = SRC.read_text(encoding='utf-8').splitlines()
if lines and lines[0].startswith('\ufeff'):
    lines[0] = lines[0][1:]

# flux interleaved : (type, text) où type ∈ {matn, sharh}
tokens = []  # (kind, text)
sharh_buf = []


def flush_sharh():
    global sharh_buf
    if sharh_buf:
        txt = ' '.join(sharh_buf)
        txt = re.sub(r'\s+', ' ', txt).strip()
        if txt:
            tokens.append(('sharh', txt))
        sharh_buf = []


NOISE_REF = re.compile(r'^[0-9٠-٩/ ٠-٩]+$')


def _is_matn_noise(inner):
    """Références (page, verset, année) à ne pas traiter comme matn."""
    if NOISE_REF.match(inner):
        return True
    n = _norm(inner)
    if re.fullmatch(r'ص/\d+', n):  # page (ص/٣٢٠)
        return True
    if 'الايه' in n:  # référence coranique (الشورى الآية ٣٠)
        return True
    if re.fullmatch(r'\d+ه', n):  # année hégirienne (١١٦١ه)
        return True
    return False


def clean_sharh(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = s.replace('**', '').replace('*', '')
    s = H.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()


for ln in lines:
    s = ln.strip()
    # ignorer notes de bas de page, numéros de page, titres, en-têtes
    if re.match(r'^\([0-9٠-٩]+\)', s):
        continue
    if re.match(r'^-[0-9٠-٩]+-$', s):
        continue
    if re.match(r'^#{1,3}\s', s) and ('الدرر' in s or 'في شرح' in s):
        continue
    if s in ('بسم الله الرحمن الرحيم', '* * *', '***', '---', '```markdown', '```'):
        continue
    if re.match(r'^الدرر السنية', s) and len(s) < 70:  # en-tête courant
        continue
    if s.startswith('#') and 'الدرر' not in s and 'في شرح' not in s:
        continue
    # page de titre
    if s in ('**تأليف**', 'تأليف') or s.startswith('د. الطاهر') or s.startswith('قال الشيخ الإمام'):
        continue

    pos = 0
    skip_next_matn = False
    for m in re.finditer(r'\(([^()]*)\)', s):
        before = s[pos:m.start()]
        if before.strip():
            sharh_buf.append(clean_sharh(before))
        inner = m.group(1).strip()
        inner = inner.replace('**', '').replace('*', '').strip()
        pos = m.end()
        if not inner or _is_matn_noise(inner):
            continue
        if inner == 'باب':
            skip_next_matn = True  # sauter « باب » et le nom du chapitre qui suit
            continue
        if skip_next_matn:
            skip_next_matn = False
            continue  # sauter le nom du chapitre (redondant avec le titre)
        flush_sharh()
        tokens.append(('matn', inner))
    tail = s[pos:]
    if tail.strip():
        sharh_buf.append(clean_sharh(tail))
flush_sharh()

# ─── reconstituer le matn et l'ancrer ──────────────────────────────────────
matn_tokens = [t for t in tokens if t[0] == 'matn']
matn_norm = [_norm(t[1]) for t in matn_tokens]

# positions cumulées dans le matn normalisé joint
_cum = []
_pos = 0
for _i, _n in enumerate(matn_norm):
    _cum.append((_i, _pos, _pos + len(_n)))
    _pos += len(_n) + 1
_joined = ' '.join(matn_norm)


def _tok_index(p):
    for i, s, e in _cum:
        if s <= p < e:
            return i
    return None


anchors = []
for anchor, title in LESSONS:
    a = _norm(anchor)
    p = _joined.find(a)
    idx = _tok_index(p) if p >= 0 else None
    if idx is None:
        print(f'ANCRE NON TROUVÉE : {a!r} ({title})')
        continue
    anchors.append((idx, title))

anchors.sort(key=lambda x: x[0])
bounds = [a[0] for a in anchors] + [len(matn_tokens)]
lessons = []
for i, (idx, title) in enumerate(anchors):
    start = bounds[i]
    end = bounds[i + 1]
    if start >= end:
        continue
    matn_phrases = [t[1] for t in matn_tokens[start:end]]
    matn_text = strip_tashkeel(' '.join(matn_phrases))
    matn_text = re.sub(r'\[\d+\]', '', matn_text)
    matn_text = re.sub(r'\s+', ' ', matn_text).strip()
    lessons.append({'title': title, 'matn': matn_text, 'start': start, 'end': end})

# ─── associer le sharh (entre les positions source des matn) ──────────────
# reprendre le flux : pour chaque token matn (ordre), lui associer le sharh qui précède
# → on regroupe le sharh entre la 1re et la dernière phrase matn de chaque leçon
# marqueurs d'intro de la leçon suivante (à exclure du sharh courant)
INTRO_MARKERS = ['وأشار المصنف', 'قدم الشيخ رحمه الله', 'ثم قال رحمه الله',
                 'فقال رحمه الله', 'ثم لما فرغ رحمه الله', 'ثم شرع رحمه الله',
                 'ثم بعد أن أنهى الشيخ', 'ثم لما أكمل الشيخ']

# passages à retirer du sharh (références à d'autres ouvrages de l'auteur…)
DROP_PHRASES = [
    'وقد عددنا من الردة بأقسامها الثلاثة الاعتقادية والفعلية والقولية أمثلة كثيرة منتشرة بين الناس في أيامنا في كتابنا "عمدة السالك شرح مختصر ابن مسعود على مذهب مالك" وذكرنا بعض من ألف في التحذير منها وخصها بالتأليف من مشايخ مذهبنا ومذاهب أهل السنة من الشافعية والحنابلة والحنفية',
]


def sharh_for(lesson):
    matn_positions = [k for k, t in enumerate(tokens) if t[0] == 'matn']
    k_start = matn_positions[lesson['start']]
    next_first = lesson['end']
    k_end = matn_positions[next_first] - 1 if next_first < len(matn_positions) else len(tokens) - 1
    parts = []
    for k in range(k_start, k_end + 1):
        if tokens[k][0] == 'sharh':
            parts.append(tokens[k][1])
    text = ' '.join(parts)
    text = re.sub(r'\(\d+/\d+\)', '', text)
    text = re.sub(r'\(\d+\)', '', text)
    text = re.sub(r'\[\d+\]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    for phrase in DROP_PHRASES:
        text = text.replace(phrase, '')
    text = re.sub(r'\s+', ' ', text).strip()
    # tronquer au premier marqueur d'intro de la leçon suivante
    for mk in INTRO_MARKERS:
        p = text.find(mk)
        if p > 0:
            text = text[:p].strip()
            break
    paras = re.split(r'(?<=[.؟!٠])\s+', text)
    return [p for p in paras if p and re.search(r'[\u0621-\u064a]', p)]


for d in lessons:
    d['sharh'] = []
for d in lessons:
    d['sharh'] = sharh_for(d)

print(f'{len(lessons)} leçons ancrées')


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
"""


def _shell(title, nav_html, body_html):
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
      <nav class="top">
        {nav_html}
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(title)}</h1>
        <p class="sub">{H.escape(BOOK_TITLE)} — {SHEIKH}</p>
      </header>
{body_html}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def lesson_page(d, prev, nxt):
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="{CATEGORY_URL}">↑ {H.escape(CATEGORY)}</a>')
    matn = f'<div class="matn">{H.escape(d["matn"])}</div>'
    paras = '\n'.join(f'<p>{H.escape(p)}</p>' for p in d['sharh'])
    vnav = f'''      <div class="vnav">
        {prev_html}
        <a href="{BOOK_URL}">↑ {H.escape(BOOK_TITLE)}</a>
        {next_html}
      </div>'''
    article = f'''      <article>
{matn}
{paras}
      </article>'''
    return _shell(d['title'], nav, vnav + '\n' + article)


def book_page(all_lessons):
    cards = '\n'.join(
        f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
        f'<span class="label">{H.escape(x["title"])}</span></a>'
        for x in all_lessons)
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="{CATEGORY_URL}">↑ {H.escape(CATEGORY)}</a>')
    body = f'      <div class="topics">\n{cards}\n      </div>'
    return _shell(BOOK_TITLE, nav, body)


# ─── écriture ──────────────────────────────────────────────────────────────
for _f in _glob.glob(str(OUT / '[0-9]*.html')):
    Path(_f).unlink()

for i, d in enumerate(lessons):
    d['num'] = i + 1

for i, d in enumerate(lessons):
    prev = lessons[i - 1] if i > 0 else None
    nxt = lessons[i + 1] if i < len(lessons) - 1 else None
    (OUT / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt), encoding='utf-8')

(OUT / 'index.html').write_text(book_page(lessons), encoding='utf-8')
print(f'{len(lessons)} leçons écrites dans {OUT}')
