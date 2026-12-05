#!/usr/bin/env python3
"""Génère les livres de la catégorie « مناسبات إسلامية » (عيد الأضحى، عاشوراء،
رأس السنة الهجرية، شهر رمضان) à partir des articles du site سحنون."""
import re
import json
import html as H
import glob as _glob
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
CATEGORY = 'مناسبات إسلامية'
CATEGORY_SLUG = 'munasabat-islamiyya'
CATEGORY_URL = f'/{CATEGORY_SLUG}/'

DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)


def _norm(s):
    s = strip_tashkeel(s)
    for a, b in [('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ء', 'ا'),
                 ('ؤ', 'و'), ('ئ', 'ي'), ('ى', 'ي'), ('ة', 'ه')]:
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def clean_content(raw):
    s = re.sub(r'<br\s*/?>', '\n', raw)
    s = re.sub(r'</p>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = H.unescape(s)
    s = s.replace('\xa0', ' ')
    paras = [re.sub(r'\s+', ' ', p).strip() for p in s.split('\n')]
    return [p for p in paras if p]


# ─── configuration des livres (ids dans l'ordre souhaité) ─────────────────
BOOKS = [
    {
        'title': 'عيد الأضحى',
        'slug': 'eid-al-adha',
        'data': 'adha_data.json',
        'ids': [28265, 28268, 28271, 28273, 28482, 29215, 28479, 28488,
                28493, 28472, 21645, 5896, 5891, 5884, 28470, 28486,
                28354, 5865, 5860, 5863, 5906, 5872, 5867, 28218, 15475, 5877],
        'titles': {
            15475: 'قصة الذبيح إسماعيل عليه السلام',
            5877: 'قصة الذبيح إسماعيل عليه السلام (رواية أخرى)',
        },
    },
    {
        'title': 'عاشوراء',
        'slug': 'ashura',
        'data': 'ashura_data.json',
        'ids': [20334, 15740, 7520, 15728],
        'titles': {},
    },
    {
        'title': 'رأس السنة الهجرية',
        'slug': 'ras-assana-al-hijriyya',
        'data': 'ras-assana_data.json',
        'ids': [2789, 20256, 20224, 20272],
        'titles': {},
    },
    {
        'title': 'شهر رمضان',
        'slug': 'ramadan',
        'data': 'ramadan_data.json',
        'ids': [6606, 2953],
        'titles': {2953: 'فوائد منثورة عن ليلة القدر'},
    },
    {
        'title': 'المولد النبوي الشريف',
        'slug': 'mawlid',
        'data': 'mawlid_data.json',
        'themes': [
            ('مشروعية الاحتفال بالمولد والرد على المنكرين', [29369, 29365, 29362, 29357, 29353, 28678, 19912, 19784, 16052, 15969, 15957, 14924, 14922, 14918, 14915, 14913, 14905, 14900, 14898, 14892, 8268, 8266, 8262, 3703, 6265, 3008]),
            ('مولده الشريف', [20325, 20317, 16271, 16022, 16013, 16011, 16008, 16005, 16000, 15998, 15996, 15992, 15990, 15975, 15972, 15966, 8260, 5851, 5854]),
            ('صفاته وشمائله وأخلاقه', [29405, 29350, 29339, 20306, 20167, 19896, 18952, 16043, 15994, 15988, 15985, 14878, 8264, 15880]),
            ('محبته ومدحه وفضله', [21666, 20351, 19941, 19903, 19876, 19847, 19481, 16263, 15977, 15963, 8258, 12403, 28567, 23429]),
            ('تاريخ الاحتفال بالمولد', [15979, 8240, 8238, 8236, 8271, 8273, 28501, 28505, 8275, 2626, 2621]),
            ('إحياء المولد ووفاته ودفنه', [28719, 15883, 15959, 15876, 16266]),
        ],
        'titles': {},
    },
]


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
      .topics { display:grid; gap:.8rem; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold);
        display:flex; align-items:center; gap:.6rem; }
      .section-title::after { content:''; flex:1; height:1px; background:var(--border); }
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
      </header>
{body_html}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def lesson_page(d, prev, nxt, book_title, book_url):
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="{CATEGORY_URL}">↑ {H.escape(CATEGORY)}</a>')
    paras = '\n'.join(f'<p>{H.escape(p)}</p>' for p in d['paras'])
    vnav = f'''      <div class="vnav">
        {prev_html}
        <a href="{book_url}">↑ {H.escape(book_title)}</a>
        {next_html}
      </div>'''
    article = f'''      <article>
{paras}
      </article>'''
    return _shell(d['title'], nav, vnav + '\n' + article)


def book_page(all_lessons, book_title):
    # regrouper par thème (None = liste plate)
    groups = []
    for d in all_lessons:
        theme = d.get('theme')
        if not groups or groups[-1][0] != theme:
            groups.append([theme, [d]])
        else:
            groups[-1][1].append(d)
    parts = []
    for theme, lst in groups:
        cards = '\n'.join(
            f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
            f'<span class="label">{H.escape(x["title"])}</span></a>'
            for x in lst)
        if theme:
            parts.append(f'<div class="section-title">{H.escape(theme)} ({len(lst)})</div>')
        parts.append(f'<div class="topics">\n{cards}\n      </div>')
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="{CATEGORY_URL}">↑ {H.escape(CATEGORY)}</a>')
    body = '\n'.join(parts)
    return _shell(book_title, nav, body)


# ─── génération ────────────────────────────────────────────────────────────
for book in BOOKS:
    title = book['title']
    slug = book['slug']
    out = ROOT / CATEGORY_SLUG / slug
    out.mkdir(parents=True, exist_ok=True)
    book_url = f'/{CATEGORY_SLUG}/{slug}/'

    raw = json.load(open(ROOT / 'scripts' / book['data'], encoding='utf-8'))
    posts = {p['id']: p for p in raw}

    lessons = []
    # construire la liste ordonnée (thème optionnel)
    if 'themes' in book:
        ordered = [(pid, theme) for theme, ids in book['themes'] for pid in ids]
    else:
        ordered = [(pid, None) for pid in book['ids']]
    for i, (pid, theme) in enumerate(ordered, 1):
        p = posts[pid]
        src_title = H.unescape(p['title']['rendered'])
        lesson_title = book['titles'].get(pid) or strip_tashkeel(re.sub(r'\s+', ' ', src_title).strip())
        paras = clean_content(p['content']['rendered'])
        if paras and (_norm(paras[0]) == _norm(lesson_title) or _norm(paras[0]) == _norm(src_title)):
            paras = paras[1:]
        lessons.append({'num': i, 'title': lesson_title, 'paras': paras, 'theme': theme})

    for _f in _glob.glob(str(out / '[0-9]*.html')):
        Path(_f).unlink()
    for i, d in enumerate(lessons):
        prev = lessons[i - 1] if i > 0 else None
        nxt = lessons[i + 1] if i < len(lessons) - 1 else None
        (out / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt, title, book_url), encoding='utf-8')
    (out / 'index.html').write_text(book_page(lessons, title), encoding='utf-8')
    print(f'{title}: {len(lessons)} leçons écrites')
