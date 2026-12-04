#!/usr/bin/env python3
"""Génère « أم البراهين (العقيدة الصغرى) » — الإمام السنوسي — le matn entier
en paragraphes logiques, colorés par type (واجب/مستحيل/جائز/برهان/رسل), sans tachkeel."""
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


# ─── découpage en paragraphes logiques : (marqueur de début, type) ────────
PARAGRAPHS = [
    ('الحمد لله', 'intro'),
    ('اعلم أن الحكم العقلي', 'intro'),
    ('ويجب على كل مكلف', 'intro'),
    ('فمما يجب لمولانا', 'wajib'),
    ('ثم يجب له تعالى', 'wajib'),
    ('ثم سبع صفات', 'wajib'),
    ('ومما يستحيل في حقه تعالى', 'mustahil'),
    ('وأما الجائز في حقه تعالى', 'jaiz'),
    ('أما برهان وجوده تعالى', 'burhan'),
    ('وأما برهان وجوب القدم', 'burhan'),
    ('وأما برهان وجوب البقاء', 'burhan'),
    ('وأما برهان وجوب مخالفته', 'burhan'),
    ('وأما برهان وجوب قيامه', 'burhan'),
    ('وأما برهان وجوب الوحدانية', 'burhan'),
    ('وأما برهان وجوب اتصافه', 'burhan'),
    ('وأما برهان وجوب السمع', 'burhan'),
    ('وأما برهان كون فعل الممكنات', 'burhan'),
    ('وأما الرسل عليهم الصلاة والسلام', 'rasul'),
    ('أما برهان وجوب صدقهم', 'rasul'),
    ('وأما برهان وجوب الأمانة', 'rasul'),
    ('وأما دليل جواز الأعراض', 'rasul'),
    ('ويجمع معاني هذه العقائد', 'shahada'),
    ('أما استغناؤه جل وعز', 'shahada'),
    ('وأما افتقار كل ما عداه', 'shahada'),
    ('وأما قولنا محمد رسول الله', 'shahada'),
    ('فقد بان لك تضمن كلمتي الشهادة', 'shahada'),
    ('نسأله سبحانه وتعالى', 'khatima'),
]


def full_text():
    lines = SRC.read_text(encoding='utf-8').splitlines()
    text = []
    for ln in lines[3:165]:
        s = ln.strip()
        if not s:
            continue
        if 'Scanned with CamScanner' in s:
            continue
        s = re.sub(r'\(\s*[0-9٠-٩۰-۹]+\s*\)', '', s)
        s = strip_tashkeel(s)
        s = re.sub(r'\s+', ' ', s).strip()
        if s:
            text.append(s)
    return ' '.join(text)


def split_paras():
    text = full_text()
    positions = []
    for marker, typ in PARAGRAPHS:
        idx = text.find(marker)
        if idx >= 0:
            positions.append((idx, typ))
    positions.sort(key=lambda x: x[0])
    # garder la première position triée ; découper
    paras = []
    for i, (pos, typ) in enumerate(positions):
        end = positions[i + 1][0] if i + 1 < len(positions) else len(text)
        seg = text[pos:end].strip()
        if seg:
            paras.append((typ, seg))
    return paras


CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52;
        --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; --blue:#1e40af;
        --red:#b3261e; --teal:#0f766e; }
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
      article { background:var(--card); border:1px solid var(--border); border-radius:14px;
        padding:1.6rem 1.5rem; text-align:justify; }
      article p { margin:.6rem 0; padding:.3rem .55rem; border-radius:6px; border-inline-start:3px solid transparent; }
      p.wajib { border-inline-start-color:var(--green); color:#22463a; }
      p.mustahil { border-inline-start-color:var(--red); color:#6b1f1a; }
      p.jaiz { border-inline-start-color:var(--gold); color:#6d571d; }
      p.burhan { border-inline-start-color:var(--blue); color:#1c2f66; }
      p.rasul { border-inline-start-color:var(--teal); color:#0e4f49; }
      p.shahada { border-inline-start-color:var(--green-dark); }
      p.intro, p.khatima { color:var(--ink); }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""


def page():
    paras = split_paras()
    body = '      <article>\n' + '\n'.join(
        f'<p class="{typ}">{H.escape(txt)}</p>' for typ, txt in paras) + '\n      </article>'
    return ('<!doctype html>\n'
            '<html lang="ar" dir="rtl">\n'
            '  <head>\n'
            '    <meta charset="utf-8" />\n'
            '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n'
            '    <title>' + H.escape(BOOK_TITLE) + '</title>\n'
            '    <link rel="preconnect" href="https://fonts.googleapis.com" />\n'
            '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
            '    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />\n'
            '    <style>' + CSS + '\n    </style>\n'
            '  </head>\n'
            '  <body>\n'
            '    <div class="frame">\n'
            '      <nav class="top"><a href="/">→ الرئيسية</a></nav>\n'
            '      <header>\n'
            '        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>\n'
            '        <h1>' + H.escape(BOOK_TITLE) + '</h1>\n'
            '        <p class="sub">' + H.escape(AUTHOR) + '</p>\n'
            '      </header>\n'
            + body + '\n'
            '      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>\n'
            '    </div>\n'
            '  </body>\n'
            '</html>\n')


if __name__ == '__main__':
    if '--dry-run' in sys.argv:
        paras = split_paras()
        print(f'{len(paras)} paragraphes')
        for typ, txt in paras:
            print(f'  [{typ:8s}] {txt[:60]}')
        sys.exit(0)
    for f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(f).unlink()
    (OUT / 'index.html').write_text(page(), encoding='utf-8')
    print(f'matn (paragraphes colorés) écrit dans {OUT}/index.html')
