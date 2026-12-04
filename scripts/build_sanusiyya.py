#!/usr/bin/env python3
"""Génère « أم البراهين (العقيدة الصغرى) » — الإمام السنوسي — 12 leçons.
Texte sans tachkeel. Intégration : العقيدة."""
import re
import html as H
import sys
import glob as _glob
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC = [p for p in Path('/media/malek/DONNEES/pydev/ocr/data_out').iterdir()
       if 'سنوس' in p.name][0]
OUT = ROOT / 'sanusiyya'
OUT.mkdir(parents=True, exist_ok=True)

BOOK_TITLE = 'أم البراهين — العقيدة الصغرى'
AUTHOR = 'الإمام محمد بن يوسف السنوسي'

DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIAC.sub('', s)


# ─── 12 leçons : (titre, ligne début, ligne fin) ──────────────────────────
LESSONS = [
    ('المقدمة وأقسام الحكم العقلي', 4, 7),
    ('الصفات الواجبة : الست (النفسية والسلبية)', 8, 14),
    ('الصفات الواجبة : صفات المعاني', 16, 19),
    ('الصفات الواجبة : الصفات المعنوية', 20, 22),
    ('الصفات المستحيلة على الله تعالى', 24, 38),
    ('الجائز في حق الله تعالى', 40, 40),
    ('برهان الوجود وحدوث العالم', 42, 46),
    ('برهان القدم والبقاء', 48, 53),
    ('برهان المخالفة والقيام بالنفس والوحدانية', 55, 64),
    ('برهان القدرة والإرادة والعلم والحياة والسمع والبصر والكلام', 66, 75),
    ('في حق الرسل : الواجب والمستحيل والجائز', 77, 99),
    ('تضمن الشهادة للعقائد والخاتمة', 101, 165),
]


def extract(start, end):
    lines = SRC.read_text(encoding='utf-8').splitlines()
    body = lines[start - 1:end]
    paras = []
    buf = []
    for ln in body:
        s = ln.strip()
        if not s:
            if buf:
                paras.append(' '.join(buf))
                buf = []
            continue
        # ignorer le filigrane et les marqueurs de note
        if 'Scanned with CamScanner' in s:
            continue
        s = re.sub(r'^\(\s*[0-9٠-٩۰-۹]+\s*\)\s*$', '', s)  # note standalone
        s = re.sub(r'\(\s*[0-9٠-٩۰-۹]+\s*\)', '', s)  # marqueur inline
        s = strip_tashkeel(s)
        s = re.sub(r'\s+', ' ', s).strip()
        if s:
            buf.append(s)
    if buf:
        paras.append(' '.join(buf))
    return [p for p in paras if p]


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52;
        --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%,#f3ead5 0%,var(--cream) 46%);
        color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2; }
      .frame { max-width:820px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; gap:.75rem; flex-wrap:wrap;
        padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color:var(--gold); }
      header { text-align:center; margin-bottom:1.4rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.7; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap;
        padding:.6rem .8rem; margin-bottom:1.2rem; border:1px solid var(--border); border-radius:10px;
        background:var(--card); position:sticky; top:0; z-index:10; }
      .vnav a { font-family:inherit; font-size:.95rem; padding:.3rem .9rem; text-decoration:none;
        background:var(--green); color:#fff; border-radius:8px; }
      .vnav a:hover { background:var(--green-dark); }
      .vnav a.disabled { background:#c9c0a8; pointer-events:none; }
      article { background:var(--card); border:1px solid var(--border); border-radius:14px;
        padding:1.5rem 1.4rem; text-align:justify; }
      article p { margin:.5rem 0; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .topics { display:grid; gap:.7rem; }
      .card { display:flex; align-items:center; gap:.8rem; padding:.8rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; min-width:2.2rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; padding:0 .4rem; }
      .card .label { font-size:1rem; font-weight:600; }
"""


def _shell(title, sub_html, nav_html, body_html):
    return ('<!doctype html>\n'
            '<html lang="ar" dir="rtl">\n'
            '  <head>\n'
            '    <meta charset="utf-8" />\n'
            '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n'
            '    <title>' + H.escape(title) + ' — ' + H.escape(BOOK_TITLE) + '</title>\n'
            '    <link rel="preconnect" href="https://fonts.googleapis.com" />\n'
            '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
            '    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />\n'
            '    <style>' + CSS + '\n    </style>\n'
            '  </head>\n'
            '  <body>\n'
            '    <div class="frame">\n'
            '      <nav class="top">\n        ' + nav_html + '\n      </nav>\n'
            '      <header>\n'
            '        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>\n'
            '        <h1>' + H.escape(title) + '</h1>\n'
            '        <p class="sub">' + sub_html + '</p>\n'
            '      </header>\n'
            + body_html + '\n'
            '      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>\n'
            '    </div>\n'
            '  </body>\n'
            '</html>\n')


def lesson_page(idx, title, start, end, prev_num, nxt_num):
    paras = extract(start, end)
    phtml = f'<a href="{prev_num}.html">← السابق</a>' if prev_num else '<a class="disabled">← السابق</a>'
    nhtml = f'<a href="{nxt_num}.html">التالي →</a>' if nxt_num else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="/sanusiyya/">↑ {H.escape(BOOK_TITLE)}</a>')
    body = '      <article>\n' + '\n'.join(f'<p>{H.escape(p)}</p>' for p in paras) + '\n      </article>'
    vnav = (f'      <div class="vnav">\n        {phtml}\n'
            f'        <a href="/sanusiyya/">↑ {H.escape(BOOK_TITLE)}</a>\n'
            f'        {nhtml}\n      </div>')
    return _shell(title, f'{H.escape(BOOK_TITLE)} — {H.escape(AUTHOR)}', nav, vnav + '\n' + body)


def index_page():
    cards = '\n'.join(
        f'<a class="card" href="{i}.html"><span class="dot">{ar(i)}</span>'
        f'<span class="label">{H.escape(t)}</span></a>'
        for i, (t, s, e) in enumerate(LESSONS, 1))
    nav = f'<a href="/">→ الرئيسية</a>'
    body = f'      <div class="topics">\n{cards}\n      </div>'
    return _shell(BOOK_TITLE, f'{H.escape(AUTHOR)} — {ar(len(LESSONS))} درسًا', nav, body)


if __name__ == '__main__':
    if '--dry-run' in sys.argv:
        for i, (t, s, e) in enumerate(LESSONS, 1):
            paras = extract(s, e)
            nch = sum(len(p) for p in paras)
            print(f'[{i:2d}] {t[:45]:<45} | {nch} chars')
        sys.exit(0)

    for f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(f).unlink()
    for i, (t, s, e) in enumerate(LESSONS):
        prev = i if i > 0 else None
        nxt = i + 2 if i + 1 < len(LESSONS) else None
        (OUT / f'{i+1}.html').write_text(lesson_page(i, t, s, e, prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page(), encoding='utf-8')
    print(f'{len(LESSONS)} leçons écrites dans {OUT}')
