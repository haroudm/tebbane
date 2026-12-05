#!/usr/bin/env python3
"""Génère « إظهار الإفادات » (أوجز المختصرات المالكية في علم الحال) pour la
catégorie « علم الدين الضروري » — une leçon par فصل : le متن (gras) + le تعليق
(gris). Auteur : الشيخ عمر."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/إظهار الإفادات مالكية مع تعليقا عمر دية_ocr_deepseek.md')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'izhar-al-ifadat'
OUT.mkdir(parents=True, exist_ok=True)

SHEIKH = 'الشيخ عمر'

lines = SRC.read_text(encoding='utf-8').splitlines()
if lines and lines[0].startswith('\ufeff'):
    lines[0] = lines[0][1:]

# ─── normalisation ─────────────────────────────────────────────────────────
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


def clean_heading(s):
    s = s.strip()
    s = re.sub(r'^#{1,4}\s*', '', s)
    s = s.strip('*').strip()
    s = s.strip('()').strip()
    s = re.sub(r'[\s)\d]+$', '', s)
    return s.strip()


def is_noise(s):
    s = s.strip()
    if not s:
        return True
    if re.match(r'^[0-9٠-٩]+$', s):
        return True
    return False


def is_bab(s):
    s = s.strip()
    if re.match(r'^#{1,4}\s*', s):
        s = re.sub(r'^#{1,4}\s*', '', s)
    s = s.lstrip('*').strip()
    s = s.strip('()').strip()
    n = _norm(s)
    return n.startswith('باب') and len(n) > 3


def is_fasl_matan(s):
    s = s.strip()
    return bool(re.match(r'^فَ?صْ?لٌ?\b', s)) or s.startswith('فصّل') or s.startswith('فصل')


def is_fasl_taliq(s):
    s = re.sub(r'<[^>]+>', '', s).strip()  # retirer les balises HTML résiduelles
    return s.startswith('(فصل') or s.startswith('(فَصْل') or s.startswith('(تجب')


# ─── découpage ─────────────────────────────────────────────────────────────
# le متن s'arrête au second basmala (le début des تعليقات, entre parenthèses)
split = None
for i, ln in enumerate(lines):
    s = ln.strip()
    if s.startswith('(بسم الله') and i > 200:
        split = i
        break
if split is None:
    split = 475

matan_lines = lines[:split]
taliq_lines = lines[split:]


def parse_matan(lines):
    """Retourne une liste de (باب, متن) : chaque فصل est un bloc de lignes."""
    sections = []
    cur_bab = 'المقدمة'
    cur = None
    expect_fasl = False
    for ln in lines:
        s = ln.strip()
        if is_noise(s):
            continue
        if is_bab(s):
            cur_bab = clean_heading(s)
            expect_fasl = True  # le prochain contenu démarre un nouveau فصل
            continue
        if is_fasl_matan(s) or expect_fasl:
            if cur is not None:
                sections.append((cur[0], cur[1]))
            cur = (cur_bab, [s])
            expect_fasl = False
        elif cur is not None:
            cur[1].append(s)
    if cur is not None:
        sections.append((cur[0], cur[1]))
    return sections


def parse_taliq(lines):
    """Retourne une liste de (باب, تعليق) : chaque فصل de تعليق est un bloc."""
    sections = []
    cur_bab = 'المقدمة'
    cur = None
    for ln in lines:
        s = ln.strip()
        if is_noise(s):
            continue
        if is_bab(s):
            cur_bab = clean_heading(s)
            continue
        if is_fasl_taliq(s):
            if cur is not None:
                sections.append((cur[0], cur[1]))
            cur = (cur_bab, [s])
        elif cur is not None:
            cur[1].append(s)
    if cur is not None:
        sections.append((cur[0], cur[1]))
    return sections


matan = parse_matan(matan_lines)
taliq = parse_taliq(taliq_lines)

# ─── découper « معنى لا إله إلا الله » / « معنى محمد رسول الله » ─────────
MATN_SPLITS = ['ومعنى محمد', 'وأعظم الذنوب']
TALIQ_SPLITS = ['(ومعنى محمد', '(وأعظم']

def _split_matan(matan):
    out = []
    for bab, blk in matan:
        split_done = False
        for marker in MATN_SPLITS:
            hit = next((i for i, ln in enumerate(blk) if marker in ln), None)
            if hit is None:
                continue
            ln = blk[hit]
            idx = ln.index(marker)
            before = blk[:hit] + ([ln[:idx].rstrip()] if idx > 0 else [])
            after = [ln[idx:].lstrip()] + blk[hit + 1:]
            if before:
                out.append((bab, before))
            out.append((bab, after))
            split_done = True
            break
        if not split_done:
            out.append((bab, blk))
    return out

def _split_taliq(taliq):
    out = []
    for bab, blk in taliq:
        split_done = False
        for marker in TALIQ_SPLITS:
            hit = next((i for i, ln in enumerate(blk) if ln.lstrip().startswith(marker)), None)
            if hit is None:
                continue
            before, after = blk[:hit], blk[hit:]
            if before:
                out.append((bab, before))
            out.append((bab, after))
            split_done = True
            break
        if not split_done:
            out.append((bab, blk))
    return out

matan = _split_matan(matan)
taliq = _split_taliq(taliq)

def _split_faida(taliq):
    out = []
    for bab, blk in taliq:
        idx = next((i for i, ln in enumerate(blk) if ln.lstrip().startswith('فائدة')), None)
        if idx is None:
            out.append((bab, blk))
            continue
        if idx > 0:
            out.append((bab, blk[:idx]))
        out.append((bab, blk[idx:]))
    return out

taliq = _split_faida(taliq)

def _insert_missing_taliq(taliq):
    out = []
    inserted = False
    for bab, blk in taliq:
        head = _strip(blk[0]) if blk else ''
        if not inserted and head.startswith('(فصل') and 'مبطلات الصلاة' in head:
            out.append((bab, []))  # أركان الصلاة : تعليق manquant dans la source
            inserted = True
        out.append((bab, blk))
    return out

taliq = _insert_missing_taliq(taliq)

# ─── titres ───────────────────────────────────────────────────────────────
TITLE_OVERRIDES = [
    ('فصّل ومعنى لا إله', 'فصّل ومعنى لا إلهَ إلّا اللهُ أنْ أحدًا لا يقدرُ على الخلقِ إلّا اللهُ'),
    ('وأعظم الذنوب', 'وأعظم الذنوب الكفر بأنواعه وأشده التعطيل وأبشعه الردة'),
    ('تُسَنُّ زِيَارَةُ قَبْر', 'زيارة قبر الرسول ﷺ'),
]

def _clean_taliq_title(head):
    s = re.sub(r'<[^>]+>', '', head).strip()
    s = re.sub(r'^\(فَ?صْ?لٌ?\s*\)\s*', '', s)
    return s.strip()

def resolve_title(m, tq):
    if m:
        head = m[0]
    elif tq:
        head = _clean_taliq_title(tq[0])
        if head.startswith('فائدة'):
            return 'فائدة. من كتاب "القوانين الفقهية"'
    else:
        return ''
    for key, val in TITLE_OVERRIDES:
        if key in head:
            return val
    return head

def _is_taliq_only(blk):
    joined = _strip(' '.join(blk))
    head = blk[0].lstrip() if blk else ''
    return 'زيارة قبر' in joined or head.startswith('فائدة')

# ─── appariement par ordre, en sautant les فصول extra du تعليق ───────────
lessons = []
ti = 0
for b, m in matan:
    # sauter les فصول تعليق « extra » (زيارة قبر الرسول، فائدة…) sans متن
    while ti < len(taliq) and _is_taliq_only(taliq[ti][1]):
        lessons.append({'bab': taliq[ti][0], 'title': resolve_title([], taliq[ti][1]), 'matn': [], 'taliq': taliq[ti][1]})
        ti += 1
    tq = taliq[ti][1] if ti < len(taliq) else []
    lessons.append({'bab': b, 'title': resolve_title(m, tq), 'matn': m, 'taliq': tq})
    ti += 1
while ti < len(taliq):
    lessons.append({'bab': taliq[ti][0], 'title': resolve_title([], taliq[ti][1]), 'matn': [], 'taliq': taliq[ti][1]})
    ti += 1

# ─── regroupement des leçons en « باب الردة » ─────────────────────────────
BAB_RIDDA_PREFIXES = ('وأعظم الذنوب', 'فائدة', 'فصل يجبُ', 'فصل ويبطلُ')
for L in lessons:
    if L['title'].startswith(BAB_RIDDA_PREFIXES):
        L['bab'] = 'باب الردة'
    elif L['title'].startswith('زيارة قبر'):
        L['bab'] = 'بَابُ الْحَجِّ'

# ─── titres courts ────────────────────────────────────────────────────────
SHORT_TITLES = [
    'أعظم أمور الإسلام خمسة',
    'معنى لا إله إلا الله',
    'معنى محمد رسول الله',
    'أفضل الواجبات',
    'أعظم الذنوب',
    'فائدة',
    'وجوب العود إلى الإسلام',
    'ما يبطل بالردة',
    'علامات البلوغ',
    'الاستبراء والاستنجاء',
    'فرائض الوضوء',
    'نواقض الوضوء',
    'المياه',
    'موجبات الغسل',
    'فروض الغسل',
    'ما يحرم على المحدث',
    'جواز التيمم',
    'فرائض التيمم',
    'شروط التيمم',
    'نواقض التيمم',
    'النجاسات',
    'إزالة النجاسة',
    'الحيض',
    'أوقات الصلاة',
    'وقت الاختيار والضرورة',
    'شروط الصلاة',
    'أركان الصلاة',
    'مبطلات الصلاة',
    'ترتيب قضاء الفوائت',
    'شروط القدوة',
    'شروط صحة الجمعة',
    'ما يلزم للميت',
    'الأموال الزكوية',
    'مصارف الزكاة',
    'زكاة الفطر',
    'وجوب صوم رمضان',
    'شروط وجوب الصوم',
    'ركن الصوم',
    'كفارة من أفطر في رمضان',
    'وجوب الحج',
    'فروض الحج',
    'واجبات الحج',
    'أركان العمرة',
    'محظورات الإحرام',
    'زيارة قبر الرسول ﷺ',
    'العقود',
    'بيع الطعام الربوي',
    'الخيار في البيع',
    'أركان النكاح',
    'أركان الطلاق',
    'الواجبات القلبية',
    'معاصي القلب',
    'معاصي الجوارح',
    'التوبة',
]
for i, L in enumerate(lessons):
    if i < len(SHORT_TITLES):
        L['title'] = SHORT_TITLES[i]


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
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.7; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap;
        padding:.6rem .8rem; margin-bottom:1.2rem; border:1px solid var(--border); border-radius:10px;
        background:var(--card); position:sticky; top:0; z-index:10; }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none;
        background:var(--green); color:#fff; border-radius:8px; }
      .vnav a:hover { background:var(--green-dark); }
      .vnav a.disabled { background:#c9c0a8; pointer-events:none; }
      article { font-size:1.08rem; text-align:justify; }
      .matn { margin:1rem 0; padding:1rem 1.2rem; background:#eef3fd; border:1px solid #c6d5f0;
        border-radius:10px; font-weight:600; color:#1d4ed8; }
      .matn p { margin:.4rem 0; }
      .taliq { color:#44403c; }
      .taliq p { margin:.5rem 0; }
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
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""


def paras(block, cls):
    out = []
    buf = []
    for raw in block:
        s = re.sub(r'<[^>]+>', '', raw)
        s = s.strip('`').strip()  # retirer les balises HTML résiduelles et les ```
        if not s or s == '---':
            continue
        if cls == 'matn':
            s = strip_tashkeel(s)
        buf.append(s)
        if s.endswith(('.', '؟', '!')):
            out.append(' '.join(buf))
            buf = []
    if buf:
        out.append(' '.join(buf))
    return '\n'.join(f'<p>{H.escape(p)}</p>' for p in out)


def lesson_page(d, prev, nxt, all_lessons):
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    matn_html = paras(d['matn'], 'matn')
    taliq_html = paras(d['taliq'], 'taliq')
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(d["title"])} — {SHEIKH} — موقع الشيخ العربي التبّان</title>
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
        <a href="/ilm-addin-addaruri">↑ علم الدين الضروري</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(d["title"])}</h1>
        <p class="sub">{H.escape(d["bab"])} — {SHEIKH}</p>
      </header>
      <div class="vnav">
        {prev_html}
        <a href="/izhar-al-ifadat/">↑ إظهار الإفادات</a>
        {next_html}
      </div>
      <div class="matn">{matn_html}</div>
      <div class="taliq">{taliq_html}</div>
      <div class="vnav" style="position:static;">
        {prev_html}
        <a href="/izhar-al-ifadat/">↑ إظهار الإفادات</a>
        {next_html}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def category_page(all_lessons):
    groups = []
    for d in all_lessons:
        if not groups or groups[-1][0] != d['bab']:
            groups.append([d['bab'], [d]])
        else:
            groups[-1][1].append(d)
    parts = []
    for bab, lst in groups:
        cards = '\n'.join(
            f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
            f'<span class="label">{H.escape(x["title"])}</span></a>'
            for x in lst)
        parts.append(f'<div class="section-title">{H.escape(bab)} ({len(lst)})</div>\n<div class="topics">\n{cards}\n</div>')
    body = '\n'.join(parts)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>إظهار الإفادات — {SHEIKH} — موقع الشيخ العربي التبّان</title>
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
        <a href="/ilm-addin-addaruri">↑ علم الدين الضروري</a>
      </nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>إظهار الإفادات</h1>
        <p class="sub">علم الحال على مذهب مالك رضي الله عنه — {SHEIKH}</p>
      </header>
      {body}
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

for i, d in enumerate(lessons):
    prev = lessons[i - 1] if i > 0 else None
    nxt = lessons[i + 1] if i < len(lessons) - 1 else None
    (OUT / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt, lessons), encoding='utf-8')

(OUT / 'index.html').write_text(category_page(lessons), encoding='utf-8')

print(f'{len(lessons)} leçons écrites dans {OUT}')
print(f'matan: {len(matan)} فصول, taliq: {len(taliq)} فصول')
