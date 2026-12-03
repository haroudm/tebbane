#!/usr/bin/env python3
"""Génère la catégorie « مناسبات إسلامية » et le livre « الإسراء والمعراج »
(6 leçons, sans auteur) à partir des articles du site سحنون (isra_data.json)."""
import re
import json
import html as H
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
CATEGORY = 'مناسبات إسلامية'
CATEGORY_SLUG = 'munasabat-islamiyya'
CATEGORY_URL = f'/{CATEGORY_SLUG}/'
BOOK_TITLE = 'الإسراء والمعراج'
BOOK_SLUG = 'isra-wal-miraj'
BOOK_URL = f'/{CATEGORY_SLUG}/{BOOK_SLUG}/'
OUT = ROOT / CATEGORY_SLUG / BOOK_SLUG
OUT.mkdir(parents=True, exist_ok=True)

DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)


def _norm(s):
    s = strip_tashkeel(s)
    for a, b in [('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ء', 'ا'),
                 ('ؤ', 'و'), ('ئ', 'ي'), ('ى', 'ي'), ('ة', 'ه')]:
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


# ─── leçons (id WordPress, titre) — ordre : du plus complet au plus court ─
LESSONS = [
    (28649, 'من معجزات رسول الله ﷺ الإسراء والمعراج'),
    (20085, 'معجزة الإسراء والمعراج'),
    (20762, 'الإسراء (خطبة)'),
    (3251, 'الإسراء (الآية الكريمة)'),
    (3396, 'الإسراء والمعراج في ليلة واحدة بروح الرسول وجسده يقظة'),
    (3398, 'المعراج'),
]


def clean_content(raw):
    s = re.sub(r'<br\s*/?>', '\n', raw)
    s = re.sub(r'</p>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = H.unescape(s)
    s = s.replace('\xa0', ' ')
    paras = [re.sub(r'\s+', ' ', p).strip() for p in s.split('\n')]
    return [p for p in paras if p]


raw_data = json.load(open(ROOT / 'scripts' / 'isra_data.json', encoding='utf-8'))
posts = {p['id']: {
    'title': H.unescape(p['title']['rendered']),
    'paras': clean_content(p['content']['rendered']),
} for p in raw_data}

lessons = []
for i, (pid, title) in enumerate(LESSONS, 1):
    src_title = posts[pid]['title']
    paras = posts[pid]['paras']
    # retirer le 1er paragraphe s'il répète le titre (affiché ou source)
    if paras and (_norm(paras[0]) == _norm(title) or _norm(paras[0]) == _norm(src_title)):
        paras = paras[1:]
    lessons.append({'num': i, 'title': title, 'paras': paras})

print(f'{len(lessons)} leçons')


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
  </head>
  <body>
    <div class="frame">
      <nav class="top">
        {nav_html}
      </nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(title)}</h1>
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
    paras = '\n'.join(f'<p>{H.escape(p)}</p>' for p in d['paras'])
    vnav = f'''      <div class="vnav">
        {prev_html}
        <a href="{BOOK_URL}">↑ {H.escape(BOOK_TITLE)}</a>
        {next_html}
      </div>'''
    article = f'''      <article>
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


def category_page():
    card = (f'<a class="card" href="{BOOK_SLUG}/"><span class="dot">١</span>'
            f'<span class="label">{H.escape(BOOK_TITLE)}</span></a>')
    nav = '<a href="/">→ الرئيسية</a>'
    body = f'''      <div class="section-title">الكتب (١)</div>
      <div class="topics">
        {card}
      </div>'''
    return _shell(CATEGORY, nav, body)


# ─── écriture ──────────────────────────────────────────────────────────────
import glob as _glob
for _f in _glob.glob(str(OUT / '[0-9]*.html')):
    Path(_f).unlink()

for i, d in enumerate(lessons):
    prev = lessons[i - 1] if i > 0 else None
    nxt = lessons[i + 1] if i < len(lessons) - 1 else None
    (OUT / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt), encoding='utf-8')

(OUT / 'index.html').write_text(book_page(lessons), encoding='utf-8')
(ROOT / CATEGORY_SLUG / 'index.html').write_text(category_page(), encoding='utf-8')
print(f'{len(lessons)} leçons écrites dans {OUT}')
