#!/usr/bin/env python3
"""Génère « شرح متن الدرر اللوامع » (ملخّص شرح مكتوب) — 10 leçons.
Matn (vers corrects) extrait de al-durar-al-lawami.html ; شرح extrait du source OCR."""
import re
import html as H
import glob as _glob
import sys
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/697954697-شرح-متن-الدرر-اللوامع_ocr_gemini.md')
MATN = ROOT / 'al-durar-al-lawami.html'
OUT = ROOT / 'sharh-al-durar-al-lawami'
OUT.mkdir(parents=True, exist_ok=True)

SERIES = 'شرح متن الدرر اللوامع'
AUTHOR = 'الإمام أبو الحسن علي بن محمد الرباطي (ابن بَرِّي)'

DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIAC.sub('', s)


# ─── vers du matn (source de vérité : al-durar-al-lawami.html) ─────────────
def load_matn_verses():
    html = MATN.read_text(encoding='utf-8')
    verses = {}
    for m in re.finditer(r'<div class="verse">\s*<span class="vnum">(\d+)</span>\s*<span class="hemi">(.*?)</span>\s*<span class="hemi">(.*?)</span>\s*</div>', html, re.DOTALL):
        num = int(m.group(1))
        h1 = re.sub(r'<[^>]+>', '', m.group(2)).strip()
        h2 = re.sub(r'<[^>]+>', '', m.group(3)).strip()
        verses[num] = (strip_tashkeel(h1), strip_tashkeel(h2))
    return verses


VERSES = load_matn_verses()

# ─── les 10 leçons : titre, vers du matn, plage de lignes du شرح, vers plats à exclure ──
LESSONS = [
    # (titre, [n° de vers], sharh_start, sharh_end, [lignes-vers-plats à exclure])
    ('افتتاح النظم — البسملة والحمدلة', [1], 18, 38, []),
    ('الصلاة على النبي وآله وصحبه', [2, 3, 4, 5], 46, 72, []),
    ('فضل علم القرآن وحملته', [6, 7, 8, 9, 10, 11], 79, 121, []),
    ('الإمام نافع وسبب اختيار مقرئه', [12, 13, 14, 15], 122, 152, []),
    ('منهج النظم وأقسامه وتسميته', [16, 17, 18, 19, 20], 165, 191, []),
    ('راويا نافع — ترجمة ورش', [21, 22], 205, 211, []),
    ('ترجمة قالون وسلسلة الإسناد', [23, 24], 223, 228, []),
    ('اصطلاح الناظم وطريق الداني', [25, 26, 27], 237, 269, [(250, 250)]),
    ('مقدمات علم القراءات', [28, 29, 30, 31, 32], 275, 315, [(272, 273)]),
    ('باب الاستعاذة', [33, 34, 35], 327, 393, [(341, 342)]),
]

LINES = SRC.read_text(encoding='utf-8').splitlines()

PAGE_MARK = re.compile(r'^\s*[٠-٩0-9]{1,3}\s*$')
PAGE_DIV = re.compile(r'^\s*<div[^>]*>\s*[٠-٩0-9]{1,3}\s*</div>\s*$')
SEP = re.compile(r'^\s*-{3,}\s*$')

# blocs de vers : soit sur une ligne (tags fermants inclus), soit multi-lignes <div align="center">…</div>
VERSE_OPEN = re.compile(r'^\s*<(div align="center"|center|p align="center")>')
VERSE_CLOSE_AT_END = re.compile(r'</(div|center|p)>\s*$')
VERSE_CLOSE = re.compile(r'^\s*</(div|center|p)>')


def extract_sharh(start, end, exclude):
    """Renvoie la liste des lignes de شرح (nettoyées en blocs)."""
    excl = {n for a, b in exclude for n in range(a, b + 1)}
    out = []
    in_verse = False
    for i in range(start - 1, end):  # 0-indexé
        n = i + 1
        if n in excl:
            continue
        s = LINES[i].strip()
        if not s:
            continue
        if VERSE_OPEN.match(s):
            in_verse = True
            if VERSE_CLOSE_AT_END.search(s):
                in_verse = False  # bloc mono-ligne
            continue
        if in_verse:
            if VERSE_CLOSE.match(s):
                in_verse = False
            continue
        if PAGE_MARK.match(s) or PAGE_DIV.match(s) or SEP.match(s):
            continue
        if s in ('وقوله:', 'وقوله', 'وقوله :', '**وقوله:**'):
            continue
        out.append(s)
    return out


def inline(s):
    """Échappe le texte puis produit <strong> et <span class="q|r"> propres."""
    # extraire les spans colorés en placeholders (avant échappement)
    spans = []
    def _span(m):
        cls = 'q' if 'green' in m.group(1) else 'r'
        spans.append((cls, m.group(2)))
        return f'\x00S{len(spans)-1}\x00'
    s = re.sub(r'<span style="color:(green|red)">(.*?)</span>', _span, s)
    # retirer les autres balises HTML
    s = re.sub(r'<[^>]+>', '', s)
    # échapper le texte
    s = H.escape(s)
    # gras **...** → <strong> (les * ne sont pas échappés)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = s.replace('\\*\\*\\*', '').replace('***', '')
    s = re.sub(r'\*{1,2}', '', s)
    # restaurer les spans colorés
    for i, (cls, txt) in enumerate(spans):
        s = s.replace(f'\x00S{i}\x00', f'<span class="{cls}">{H.escape(txt)}</span>')
    return s


def sharh_html(lines):
    blocks = []   # (type, [lines])
    for s in lines:
        t = inline(s).strip()
        if not t:
            continue
        if t.startswith('- '):
            blocks.append(('li', t[2:].strip()))
        elif re.match(r'^\d+\s', t):
            blocks.append(('sec', t))
        elif t.startswith('❖'):
            blocks.append(('note', t.lstrip('❖ ').strip()))
        else:
            blocks.append(('p', t))
    # assembler en HTML : regrouper les li consécutifs
    html = []
    i = 0
    while i < len(blocks):
        typ, txt = blocks[i]
        if typ == 'li':
            items = []
            while i < len(blocks) and blocks[i][0] == 'li':
                items.append(blocks[i][1])
                i += 1
            html.append('<ul>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>')
            continue
        if typ == 'note':
            html.append(f'<p class="note">{txt}</p>')
        elif typ == 'sec':
            html.append(f'<p class="sec">{txt}</p>')
        else:
            html.append(f'<p>{txt}</p>')
        i += 1
    return '\n'.join(html)


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52; --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%, #f3ead5 0%, var(--cream) 46%); color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2.1; overflow-x:hidden; }
      .frame { max-width:780px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; align-items:center; gap:.75rem; padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color:var(--gold); }
      header { text-align:center; margin-bottom:1.6rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.9; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap; padding:.6rem .8rem; margin-bottom:1rem; border:1px solid var(--border); border-radius:10px; background:var(--card); }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none; background:var(--green); color:#fff; border-radius:8px; }
      .vnav a.disabled { opacity:.4; pointer-events:none; }
      article { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:1.4rem 1.3rem; font-size:1.08rem; text-align:justify; }
      .matn { margin:0 0 1.2rem; padding:1.1rem 1.1rem; background:#eef3fd; border:1px solid #c6d5f0; border-radius:10px; }
      .matn .verse { font-weight:600; color:#1d4ed8; font-size:1.28rem; text-align:center; line-height:2.1; margin:.15rem 0; }
      .matn .vnum { color:var(--gold); font-weight:700; margin-inline-end:.4rem; font-size:1rem; }
      .sharh p { margin:.6rem 0; color:#44403c; }
      .sharh ul { margin:.5rem 0 .8rem; padding-inline-start:1.4rem; color:#44403c; }
      .sharh li { margin:.25rem 0; }
      .sharh strong { color:#14532d; font-weight:700; }
      .sharh .sec { color:var(--green-dark); font-weight:700; margin:1rem 0 .4rem; }
      .sharh .q { color:#166534; font-weight:600; }
      .sharh .r { color:#b91c1c; font-weight:600; }
      .sharh .note { color:#14532d; }
      .topics { display:grid; gap:.5rem; }
      .card { display:flex; gap:.7rem; align-items:center; background:var(--card); border:1px solid var(--border); border-radius:12px; padding:.6rem .9rem; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .dot { flex:0 0 auto; width:1.9rem; height:1.9rem; display:flex; align-items:center; justify-content:center; border-radius:50%; background:var(--green); color:#fff; font-size:.8rem; }
      .card .label { font-weight:600; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""


def matn_html(nums):
    rows = []
    for n in nums:
        h1, h2 = VERSES.get(n, ('', ''))
        rows.append(f'<div class="verse"><span class="vnum">{ar(n)}</span>{H.escape(h1)} • {H.escape(h2)}</div>')
    return '<div class="matn">\n' + '\n'.join(rows) + '\n</div>'


def lesson_page(d, prev, nxt):
    prev_html = f'<a href="{prev}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    title = d['title']
    sharh = sharh_html(d['sharh'])
    return ('<!doctype html>\n'
            '<html lang="ar" dir="rtl">\n'
            '  <head>\n'
            '    <meta charset="utf-8" />\n'
            '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n'
            '    <title>' + H.escape(title) + ' — ' + H.escape(SERIES) + '</title>\n'
            '    <link rel="preconnect" href="https://fonts.googleapis.com" />\n'
            '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
            '    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />\n'
            '    <style>' + CSS + '\n    </style>\n'
            '  <link rel="icon" href="/favicon.png" type="image/png"></head>\n'
            '  <body>\n'
            '    <div class="frame">\n'
            '      <nav class="top"><a href="/">→ الرئيسية</a><a href="/sharh-al-durar-al-lawami/">↑ ' + H.escape(SERIES) + '</a></nav>\n'
            '      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">\n'
            '        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>\n'
            '        <h1>' + H.escape(title) + '</h1>\n'
            '        <p class="sub">' + H.escape(SERIES) + ' — ' + H.escape(AUTHOR) + '</p>\n'
            '      </header>\n'
            '      <div class="vnav">' + prev_html + '<a href="/sharh-al-durar-al-lawami/">↑ الفهرس</a>' + next_html + '</div>\n'
            '      <article>\n'
            + matn_html(d['verses']) + '\n'
            '        <div class="sharh">\n' + sharh + '\n        </div>\n'
            '      </article>\n'
            '      <div class="vnav" style="position:static;">' + prev_html + '<a href="/sharh-al-durar-al-lawami/">↑ الفهرس</a>' + next_html + '</div>\n'
            '      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>\n'
            '    </div>\n'
            '  </body>\n'
            '</html>\n')


def index_page(lessons):
    cards = '\n'.join(
        f'<a class="card" href="{i+1}.html"><span class="dot">{ar(i+1)}</span><span class="label">{H.escape(t)}</span></a>'
        for i, (t, *_rest) in enumerate(lessons))
    return ('<!doctype html>\n'
            '<html lang="ar" dir="rtl">\n'
            '  <head>\n'
            '    <meta charset="utf-8" />\n'
            '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n'
            '    <title>' + H.escape(SERIES) + '</title>\n'
            '    <link rel="preconnect" href="https://fonts.googleapis.com" />\n'
            '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
            '    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />\n'
            '    <style>' + CSS + '\n    </style>\n'
            '  <link rel="icon" href="/favicon.png" type="image/png"></head>\n'
            '  <body>\n'
            '    <div class="frame">\n'
            '      <nav class="top"><a href="/">→ الرئيسية</a></nav>\n'
            '      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">\n'
            '        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>\n'
            '        <h1>' + H.escape(SERIES) + '</h1>\n'
            '        <p class="sub">' + H.escape(AUTHOR) + ' — ' + ar(len(lessons)) + ' دروس</p>\n'
            '      </header>\n'
            '      <div class="topics">\n' + cards + '\n      </div>\n'
            '      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>\n'
            '    </div>\n'
            '  </body>\n'
            '</html>\n')


def build():
    lessons = []
    for i, (title, nums, s, e, excl) in enumerate(LESSONS):
        sharh = extract_sharh(s, e, excl)
        lessons.append({'n': i + 1, 'title': title, 'verses': nums, 'sharh': sharh})

    if '--dry-run' in sys.argv:
        for d in lessons:
            print(f'[{d["n"]:2d}] {d["title"]:<34} | vers {len(d["verses"]):2d} | شرح {len(d["sharh"]):3d} lignes')
        sys.exit(0)

    for f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(f).unlink()
    for i, d in enumerate(lessons):
        prev = i if i > 0 else None
        nxt = i + 2 if i + 1 < len(lessons) else None
        (OUT / f'{d["n"]}.html').write_text(lesson_page(d, prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page([(d['title'],) for d in lessons]), encoding='utf-8')
    print(f'{len(lessons)} leçons écrites dans {OUT}')


if __name__ == '__main__':
    build()
