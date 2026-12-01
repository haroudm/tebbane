#!/usr/bin/env python3
"""Génère deux catégories à partir de « الأربعون النووية 1.docx.txt » :

  1. التراجم (tarajim/) — une leçon par ترجمة (biographie) : النووي، عمر،
     عبد الله بن عمر، عبد الله بن مسعود، البخاري، مسلم.
  2. شروح السنة (shuruh-assunnah/) — une leçon = texte du hadith + شرح :
     مقدمة (الباعث على التصنيف) + شرح الأحاديث ١→٤.

  Liens croisés : chaque شرح renvoie aux تراجم de ses روات, et chaque ترجمة
  renvoie aux شروح des hadiths correspondants."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/الأربعون النووية 1.docx.txt')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')

TARAJIM_DIR = ROOT / 'tarajim'
SHURUH_DIR = ROOT / 'shuruh-assunnah'
TARAJIM_DIR.mkdir(parents=True, exist_ok=True)
SHURUH_DIR.mkdir(parents=True, exist_ok=True)

# ─── Lecture ───────────────────────────────────────────────────────────────
lines = SRC.read_text(encoding='utf-8').splitlines()
if lines and lines[0].startswith('\ufeff'):
    lines[0] = lines[0][1:]

ORD = {'الأول': 1, 'الثاني': 2, 'الثالث': 3, 'الرابع': 4, 'الخامس': 5,
       'السادس': 6, 'السابع': 7, 'الثامن': 8, 'التاسع': 9, 'العاشر': 10}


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
    return (None, s)


# découper en sections (type, payload, heading_line, end_line)
sections = []
i = 0
n = len(lines)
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


def tarjama_key(heading):
    if 'عبد الله بن عمر' in heading:
        return 'abdullah-ibn-omar'
    if 'عبد الله بن مسعود' in heading:
        return 'abdullah-ibn-masud'
    if 'عمر' in heading:
        return 'omar'
    if 'البخاري' in heading:
        return 'bukhari'
    if 'مسلم' in heading:
        return 'muslim'
    if 'النووي' in heading:
        return 'nawawi'
    return None


def clean_title(heading):
    # normalise quelques fins de titre redondantes
    t = re.sub(r'رحمه الله تعالى', 'رحمه الله', heading)
    t = re.sub(r'\s*$', '', t)
    return t


TARAJIM_ORDER = ['nawawi', 'omar', 'bukhari', 'muslim',
                 'abdullah-ibn-omar', 'abdullah-ibn-masud']

TARAJIM_LABEL = {
    'nawawi': 'الإمام النووي',
    'omar': 'عمر بن الخطاب',
    'abdullah-ibn-omar': 'عبد الله بن عمر',
    'abdullah-ibn-masud': 'عبد الله بن مسعود',
    'bukhari': 'الإمام البخاري',
    'muslim': 'الإمام مسلم',
}

# slug → chemin relatif depuis une leçon de شروح السنة / التراجم
def tj_path(key):
    return f'../tarajim/{key}.html'


def sh_path(n):
    # n = numéro séquentiel de la leçon de شروح السنة (1 = مقدمة, 2 = شرح الحديث الأول …)
    return f'../shuruh-assunnah/{n}.html'


# hadiths : numéro → phrase clé (sous-titre) + تراجم liées
SHARH_SUB = {
    1: '«إنما الأعمال بالنيات» — عن عمر بن الخطاب',
    2: 'حديث جبريل — الإسلام والإيمان والإحسان — عن عمر',
    3: '«بني الإسلام على خمس» — عن عبد الله بن عمر',
    4: '«إن أحدكم يُجمع خلقه في بطن أمه» — عن عبد الله بن مسعود',
}

# تراجم liées à chaque شرح (رواة)
SHARH_TO_TARAJIM = {
    1: ['omar', 'bukhari', 'muslim'],
    2: ['omar'],
    3: ['abdullah-ibn-omar'],
    4: ['abdullah-ibn-masud'],
}

# hadiths liés à chaque ترجمة (ordre séquentiel de شروح السنة : 2 = شرح الحديث الأول …)
TARAJIM_TO_SHARH = {
    'nawawi': [],           # l'auteur → renvoie à toute la catégorie
    'omar': [2, 3],
    'abdullah-ibn-omar': [4],
    'abdullah-ibn-masud': [5],
    'bukhari': [2, 4, 5],
    'muslim': [2, 3, 4, 5],
}

# ─── Assemblage des données ────────────────────────────────────────────────
tarajim = {}   # key -> {'heading', 'body'}
hadiths = {}   # num -> body (texte du hadith)
shuruh = {}    # num -> body (شرح)
intro = None

for sec in sections:
    t = sec['type']
    if t == 'tarjama':
        key = tarjama_key(sec['payload'])
        if key:
            tarajim[key] = {'heading': sec['payload'], 'body': sec['body']}
    elif t == 'intro':
        intro = sec['body']
    elif t == 'hadith':
        num = ORD.get(sec['payload'])
        if num:
            hadiths[num] = sec['body']
    elif t == 'sharh':
        num = ORD.get(sec['payload'])
        if num:
            shuruh[num] = sec['body']

# leçons التراجم (ordre du livre)
tj_lessons = []
for idx, key in enumerate(TARAJIM_ORDER, start=1):
    if key not in tarajim:
        continue
    tj_lessons.append({
        'num': idx, 'key': key,
        'title': clean_title(tarajim[key]['heading']),
        'label': TARAJIM_LABEL.get(key, tarajim[key]['heading']),
        'body': tarajim[key]['body'],
    })

# leçons شروح السنة : 1 = مقدمة, puis شرح الحديث 1..N
sh_lessons = []
if intro is not None:
    sh_lessons.append({
        'num': 1, 'title': 'الباعث على تصنيف النووي للأربعين',
        'label': 'مقدمة — الباعث على تصنيف الأربعين',
        'matn': None, 'body': intro,
    })
ORD_WORDS = {v: k for k, v in ORD.items()}

for hadith_num in sorted(hadiths):
    seq = len(sh_lessons) + 1
    word = ORD_WORDS.get(hadith_num, str(hadith_num))
    sh_lessons.append({
        'num': seq, 'hadith': hadith_num,
        'title': f'شرح الحديث {word}',
        'label': f'شرح الحديث {word}',
        'sub': SHARH_SUB.get(hadith_num, ''),
        'matn': hadiths.get(hadith_num, []),
        'body': shuruh.get(hadith_num, []),
    })

# ─── Rendu HTML ────────────────────────────────────────────────────────────
def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def paragraphs(block, cls=None):
    out = []
    for raw in block:
        s = raw.strip()
        if not s:
            continue
        s = H.escape(s)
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


def page(title, sub, content, crumbs, extra_head=''):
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
    {extra_head}
  </head>
  <body>
    <div class="frame">
      <nav class="top">{crumbs}</nav>
      <header>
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
    crumbs = f'<a href="../">→ الرئيسية</a><a href="./">↑ التراجم</a>'
    # liens croisés → شروح السنة
    rel = []
    sh_nums = TARAJIM_TO_SHARH.get(d['key'], [])
    if d['key'] == 'nawawi':
        rel.append(('../shuruh-assunnah/', 'شروح السنة (الأربعون النووية)'))
    for sn in sh_nums:
        lesson = next(x for x in sh_lessons if x['num'] == sn)
        rel.append((f'../shuruh-assunnah/{sn}.html', lesson['label']))
    content = f'''<article>
{paragraphs(d['body'])}
</article>
{related_links(rel)}'''
    nav = f'''<div class="vnav">
{'<a href="%d.html">← السابق</a>' % prev['num'] if prev else '<a class="disabled">← السابق</a>'}
<a href="./">↑ التراجم</a>
{'<a href="%d.html">التالي →</a>' % nxt['num'] if nxt else '<a class="disabled">التالي →</a>'}
</div>'''
    html = page(d['title'], f'الترجمة {ar(d["num"])} من {ar(len(tj_lessons))}',
                nav + content, crumbs)
    (TARAJIM_DIR / f'{d["num"]}.html').write_text(html, encoding='utf-8')

# ─── Écriture des leçons de شروح السنة ─────────────────────────────────────
for d in sh_lessons:
    prev = sh_lessons[d['num'] - 2] if d['num'] > 1 else None
    nxt = sh_lessons[d['num']] if d['num'] < len(sh_lessons) else None
    crumbs = f'<a href="../">→ الرئيسية</a><a href="./">↑ شروح السنة</a>'
    rel = []
    if 'hadith' in d:
        for key in SHARH_TO_TARAJIM.get(d['hadith'], []):
            tj = next(x for x in tj_lessons if x['key'] == key)
            rel.append((tj_path(key), tj['label']))
    matn_html = ''
    if d.get('matn'):
        matn_html = f'<div class="matn">{paragraphs(d["matn"], cls="matnline")}</div>'
    content = f'''<article>
{matn_html}
{paragraphs(d['body'])}
</article>
{related_links(rel)}'''
    nav = f'''<div class="vnav">
{'<a href="%d.html">← السابق</a>' % prev['num'] if prev else '<a class="disabled">← السابق</a>'}
<a href="./">↑ شروح السنة</a>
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
    crumbs = f'<a href="../">→ الرئيسية</a><a href="{back_href}">{back_label} ←</a>'
    content = f'''<div class="section-title">{cat_title} ({len(items)})</div>
<div class="topics">
{cards}
</div>'''
    html = page(cat_title, cat_sub, content, crumbs)
    (cat_dir / 'index.html').write_text(html, encoding='utf-8')


category_index(
    TARAJIM_DIR, 'التراجم', 'تراجم الأعلام والصحابة',
    tj_lessons, '../mushaf', 'مصحف ورش')
category_index(
    SHURUH_DIR, 'شروح السنة', 'شرح الأربعين النووية',
    sh_lessons, '../tarajim', 'التراجم')

print(f'{len(tj_lessons)} ترجمة + index → {TARAJIM_DIR}')
print(f'{len(sh_lessons)} شروح + index → {SHURUH_DIR}')
