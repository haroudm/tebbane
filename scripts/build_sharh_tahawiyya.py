#!/usr/bin/env python3
"""Génère la leçon autonome « شرح بعض عبارات العقيده الطحاويه »
(extrait de « أنس المجالس » — الشيخ عبد الرزاق بن محمد الشريف)."""
import html as H
import importlib.util
from pathlib import Path

# réutiliser le parseur de أنس المجالس
spec = importlib.util.spec_from_file_location('bua', 'scripts/build_uns_al_majalis.py')
bua = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bua)

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'sharh-bad-ibarat-al-tahawiyya.html'

TITLE = 'شرح بعض عبارات العقيده الطحاويه'
AUTHOR = 'الشيخ عبد الرزاق'


def find_section():
    sections = bua.parse_part(bua.SOURCES[0][0], 'الجزء الأول')
    for sec in sections:
        if 'طحاوي' in bua.norm(sec['title']) and 'الثاني' in bua.norm(sec['title']):
            return sec
    raise SystemExit('درس غير trouvé')


def build():
    sec = find_section()
    # retirer le tachkeel du texte de la leçon
    body_lines = [bua.strip(ln) for ln in sec['body']]
    body = bua.render_body(body_lines)

    html = f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(TITLE)} — موقع الشيخ العربي التبّان</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>
      :root {{ --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52;
        --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }}
      * {{ box-sizing:border-box; }}
      body {{ margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%,#f3ead5 0%,var(--cream) 46%);
        color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2; }}
      .frame {{ max-width:820px; margin:0 auto; padding:2rem 1.25rem 4rem; }}
      nav.top {{ display:flex; justify-content:space-between; gap:.75rem; flex-wrap:wrap;
        padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }}
      nav.top a {{ color:var(--green-dark); text-decoration:none; font-weight:600; }}
      nav.top a:hover {{ color:var(--gold); }}
      header {{ text-align:center; margin-bottom:1.4rem; }}
      .basmala {{ font-size:1.25rem; font-weight:600; color:var(--green); }}
      h1 {{ margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.7; }}
      .sub {{ margin-top:.4rem; color:#7a6f58; font-size:1rem; }}
      article {{ font-size:1.1rem; text-align:justify; }}
      article p {{ margin:.55rem 0; }}
      article h3 {{ color:var(--green-dark); margin:1.2rem 0 .4rem; font-size:1.1rem; }}
      .notes {{ margin-top:1.8rem; padding:1rem 1.2rem; background:#eef6ef;
        border:1px solid #bcd9c6; border-radius:10px; }}
      .notes-title {{ font-weight:700; color:#14532d; margin-bottom:.5rem; }}
      .note-ref {{ font-weight:600; color:#14532d; margin-top:.6rem; }}
      .note-entry {{ color:#1a5c3a; font-size:.92rem; margin:.25rem 0; }}
      footer {{ margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }}
    </style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
        <a href="/dourous/">→ دروس</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(TITLE)}</h1>
        <p class="sub">{H.escape(AUTHOR)}</p>
      </header>
      <article>
{body}
      </article>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''
    OUT.write_text(html, encoding='utf-8')
    print(f'→ {OUT.name}')


if __name__ == '__main__':
    build()
