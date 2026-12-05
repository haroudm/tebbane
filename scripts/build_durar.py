#!/usr/bin/env python3
"""Génère la page « الدرر اللوامع في أصل مقرأ الإمام نافع » (منظومة ابن بَرِّي)."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/528028143-الدرر-اللوامع_ocr_deepseek.md')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'al-durar-al-lawami.html'

TITLE = 'الدرر اللوامع في أصل مقرأ الإمام نافع'
AUTHOR = 'الإمام أبو الحسن علي بن محمد الرباطي (ابن بَرِّي)'

AR_DIG = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

# diacritiques (harakat/tachkeel) à retirer de l'affichage du matn
DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)

lines = SRC.read_text(encoding='utf-8').splitlines()

# ─── parsing ───────────────────────────────────────────────────────────────
SECTION_RE = re.compile(r'^#{0,4}\s*\[?(باب|فصل|المقدمة|الخاتمة)[^\]]*\]?')
MAKHARIJ_RE = re.compile(r'^#{0,4}\s*ذكر مخارج الحروف')
VERSE_RE = re.compile(r'^([0-9]{1,3}|[٠-٩]{1,3})\s*[.\-ـ]?\s*[-ـ]?\s*(.+)$')

def parse_verse(s):
    s = s.strip().lstrip('-ـ').strip()
    m = VERSE_RE.match(s)
    if not m:
        return None
    num = m.group(1).translate(AR_DIG)
    text = m.group(2).strip()
    if len(text) < 8 or not re.search(r'[\u0621-\u064a]', text):
        return None
    return int(num), text

sections = []   # (line_index, title, level)
verses = []     # (line_index, num, text)
cur_section = 'المقدمة'
for i, ln in enumerate(lines):
    s = ln.strip()
    if not s:
        continue
    # running header (page title)
    if re.fullmatch(r'#+\s*الدرر اللوامع', s):
        continue
    if re.fullmatch(r'[٠-٩0-9]{1,3}', s):
        continue
    m = SECTION_RE.match(s) or MAKHARIJ_RE.match(s)
    if m:
        title = re.sub(r'^#{0,4}\s*\[?', '', s).rstrip(']').strip()
        cur_section = title
        sections.append((i, title))
        continue
    pv = parse_verse(s)
    if pv:
        num, text = pv
        verses.append((i, num, text, cur_section))

print(f'sections: {len(sections)}, versets: {len(verses)}')
print('min:', min(v[1] for v in verses), 'max:', max(v[1] for v in verses))

# ─── HTML ──────────────────────────────────────────────────────────────────
# TOC : sections dans l'ordre d'apparition
toc = []
for i, title in sections:
    tid = 'sec-' + str(i)
    toc.append((tid, title))

# ─── audio : section → numéro de piste (playlist) ─────────────────────────
AUDIO = {
    'المقدمة': 1,
    'باب الاستعاذة': 2,
    'باب البسملة': 3,
    'باب ميم الجمع': 4,
    'باب هاء الضمير': 5,
    'باب المد والقصر': 6,
    'باب الهمز': 7,
    'فصل في الهمزتين من كلمتين': 8,
    'فصل في همز الوصل': 9,
    'فصل في الاستفهام المكرر': 10,
    'باب الهمز المفرد': 11,
    # 12 « باب نقل الحركة » : absent du matn source
    'باب الإظهار والإدغام': 13,
    'فصل في حروف قربت مخارجها': 14,
    'فصل في أحكام النون الساكنة والتنوين': 15,
    'باب الفتح والإمالة': 16,
    'فصل': 17,
    'باب الراءات': 18,
    'باب اللامات': 19,
    'باب الوقف بالروم والإشمام ومرسوم الخط': 20,
    'فصل في اتباع مرسوم الخط': 21,
    'باب ياءات الإضافة': 22,
    # 23 « باب ياءات الزوائد » : absent du matn source
    'باب فرش الحروف': 24,
    'ذكر مخارج الحروف وصفاتها': 25,
}

CSS = """      :root { --cream:#faf6ee; --card:#ffffff; --ink:#3a3528;
        --green:#1e6b52; --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%, #f3ead5 0%, var(--cream) 46%);
        color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2.1; }
      .frame { max-width:780px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; align-items:center; gap:.75rem;
        padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color:var(--gold); }
      header { text-align:center; margin-bottom:1.6rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 .2rem; font-size:clamp(1.5rem,4vw,2rem); font-weight:700; color:var(--green-dark); line-height:1.5; }
      .subtitle { margin:.2rem 0 0; color:#7a6f58; font-size:.95rem; }
      .toc { background:var(--card); border:1px solid var(--border); border-radius:14px;
        padding:1rem 1.3rem; margin-bottom:1.4rem; box-shadow:0 1px 2px rgba(90,70,30,.04); }
      .toc h2 { margin:0 0 .5rem; font-size:1.05rem; font-weight:700; color:var(--green-dark); }
      .toc ol { margin:0; padding-inline-start:1.4rem; }
      .toc li { margin:.25rem 0; }
      article { background:var(--card); border:1px solid var(--border); border-radius:14px;
        padding:1.6rem 1.5rem; box-shadow:0 1px 2px rgba(90,70,30,.04); overflow-wrap:break-word; }
      article h2 { margin:1.8rem 0 .7rem; padding-inline-start:.6rem; border-inline-start:4px solid var(--gold);
        font-size:1.3rem; font-weight:700; color:var(--green-dark); }
      article h2:first-child { margin-top:0; }
      .verse { text-align:center; font-weight:600; color:var(--green-dark); margin:.55rem 0 1rem;
        font-size:1.18rem; }
      .vnum { color:var(--gold); font-size:.8em; margin-inline-end:.5rem; font-weight:700; }
      .verse .hemi { display:block; line-height:1.9; }
      .audio { margin:.3rem 0 .6rem; }
      .audio audio { width:100%; max-width:520px; display:block; margin:0 auto; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""

toc_html = '\n'.join(f'<li><a href="#{tid}">{H.escape(title)}</a></li>' for tid, title in toc)

# article : verses grouped by section
article_parts = []
for i, title in sections:
    tid = 'sec-' + str(i)
    article_parts.append(f'<h2 id="{tid}">{H.escape(title)}</h2>')
    track = AUDIO.get(title)
    if track:
        article_parts.append(
            f'<div class="audio"><audio controls preload="none" '
            f'src="/al-durar-al-lawami/audio/{track:02d}.mp3"></audio></div>')
    for vi, num, text, sec in verses:
        if sec == title:
            vtxt = H.escape(strip_tashkeel(text))
            parts = re.split(r'\s*[*❖✽]\s*', vtxt, maxsplit=1)
            if len(parts) == 2:
                # le 2e hémistiche peut encore contenir un séparateur (versets fusionnés OCR)
                second = re.sub(r'\s*[*❖✽]\s*', ' — ', parts[1]).strip()
                article_parts.append(
                    f'<div class="verse"><span class="vnum">{num}</span>'
                    f'<span class="hemi">{parts[0]}</span>'
                    f'<span class="hemi">{second}</span></div>')
            else:
                article_parts.append(f'<div class="verse"><span class="vnum">{num}</span>{vtxt}</div>')
article_html = '\n'.join(article_parts)

html = f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{TITLE} — {AUTHOR}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="./">→ الرئيسية</a>
        <a href="tajweed">→ التجويد</a>
      </nav>
      <header><img src="/logo2.jpg" alt="الشعار" style="display:block;margin:0 auto .8rem;width:100%;max-width:640px;height:auto;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{TITLE}</h1>
        <p class="subtitle">{AUTHOR}</p>
      </header>
      <div class="toc">
        <h2>الفهرس</h2>
        <ol>
{toc_html}
        </ol>
      </div>
      <article>
{article_html}
      </article>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''

OUT.write_text(html, encoding='utf-8')
print(f'écrit {OUT} ({len(verses)} versets, {len(sections)} sections)')
