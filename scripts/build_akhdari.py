#!/usr/bin/env python3
"""Génère les leçons de « متن مختصر الأخضري » (علم الدين الضروري) — une leçon par فصل."""
import re
import html as H
from pathlib import Path

# diacritiques (harakat/tachkeel) à retirer de l'affichage du matn
DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/akhadari_matn.txt')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'akhdari'
OUT.mkdir(parents=True, exist_ok=True)

SHEIKH = 'الإمام أبو عبد الرحمن الأخضري'
BIO_URL = '/tarajim/28.html'
TITLE = 'متن مختصر الأخضري في فقه مالك'

# ─── leçons : (titre, ligne de début 1-indexée) ────────────────────────────
LESSONS = [
    ("المقدمة", 2),
    ("الطهارة", 51),
    ("النجاسة", 56),
    ("فرائض الوضوء", 63),
    ("سنن الوضوء", 65),
    ("من نسي سنة أو لمعة", 71),
    ("فضائل الوضوء", 74),
    ("نواقض الوضوء", 80),
    ("ما لا يحل لغير المتوضئ", 87),
    ("موجبات الغسل", 97),
    ("فرائض الغسل", 102),
    ("ما لا يحل للجنب", 116),
    ("التيمم", 119),
    ("الحيض", 124),
    ("ما لا يحل للحائض والنفساء", 125),
    ("أوقات الصلاة", 126),
    ("فرائض الصلاة وسننها وفضائلها", 128),
    ("الخشوع في الصلاة", 132),
    ("أحوال الصلاة", 133),
    ("قضاء الصلاة", 134),
    ("السهو", 137),
]

lines = SRC.read_text(encoding='utf-8').splitlines()

lessons = []
for idx, (title, start_1) in enumerate(LESSONS):
    start = start_1 - 1  # 0-indexed
    end = LESSONS[idx + 1][1] - 1 if idx + 1 < len(LESSONS) else len(lines)
    block = lines[start:end]
    # nettoyer : retirer le titre du livre en tête de la المقدمة
    body = []
    for ln in block:
        s = ln.strip()
        if not s:
            continue
        body.append(s)
    lessons.append({'num': idx + 1, 'title': title, 'body': body})

# ─── HTML ──────────────────────────────────────────────────────────────────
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
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.7; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .sub a { color:var(--green-dark); text-decoration:none; border-bottom:1px dotted var(--gold); }
      .sub a:hover { color:var(--gold); }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap; padding:.6rem .8rem; margin-bottom:1rem; border:1px solid #e5e0d4; border-radius:10px; background:#fff; }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none; background:var(--green); color:#fff; border-radius:8px; }
      .vnav a.disabled { opacity:.4; pointer-events:none; }
      article { font-size:1.08rem; text-align:justify; }
      .matn { margin:1rem 0; padding:1.2rem 1.3rem; background:#eef3fd; border:1px solid #c6d5f0; border-radius:10px; color:#1d4ed8; line-height:2.1; }
      .matn p { margin:.6rem 0; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold); }
      .topics { display:grid; grid-template-columns:1fr; gap:.5rem; }
      .card { display:flex; gap:.7rem; align-items:center; background:var(--card); border:1px solid var(--border); border-radius:12px; padding:.6rem .9rem; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .dot { flex:0 0 auto; width:1.8rem; height:1.8rem; display:flex; align-items:center; justify-content:center; border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; }
      .card .label { font-weight:600; }
      .audio { margin:0 auto 1.4rem; max-width:620px; background:var(--card);
        border:1px solid var(--border); border-radius:12px; padding:1rem 1.1rem; text-align:center; }
      .audio .alabel { font-size:.95rem; color:var(--green-dark); font-weight:700; margin-bottom:.5rem; }
      .audio audio { width:100%; }
      .related { margin-top:2rem; padding:1rem 1.2rem; border-top:2px solid var(--border); text-align:center; }
      .related .rt { font-weight:700; color:var(--gold); margin-bottom:.6rem; }
      .related a { display:inline-block; margin:.2rem .4rem; padding:.3rem .9rem; background:var(--card); border:1px solid var(--border); border-radius:8px; text-decoration:none; color:var(--green-dark); }
      .related a:hover { border-color:var(--gold); }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""


def lesson_page(d, prev, nxt, audio=False):
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    matn = '\n'.join(f'<p>{H.escape(strip_tashkeel(p))}</p>' for p in d['body'])
    audio_html = ('      <div class="audio">\n'
                  '        <div class="alabel">🎧 تلاوة المتن</div>\n'
                  '        <audio controls preload="none" src="/akhdari/audio/akhdari.mp3"></audio>\n'
                  '      </div>\n') if audio else ''
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(d["title"])} — {TITLE} — {SHEIKH}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
        <a href="/ilm-addin-addaruri">↑ علم الدين الضروري</a>
      </nav>
      <header><img src="/logo2.jpg" alt="الشعار" style="display:block;margin:0 auto .8rem;width:100%;max-width:640px;height:auto;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(d["title"])}</h1>
        <p class="sub"><a href="{BIO_URL}">{SHEIKH}</a></p>
      </header>
{audio_html}      <div class="vnav">{prev_html}<a href="/akhdari/">↑ مختصر الأخضري</a>{next_html}</div>
      <article>
        <div class="matn">{matn}</div>
      </article>
      <div class="vnav" style="position:static;">{prev_html}<a href="/akhdari/">↑ مختصر الأخضري</a>{next_html}</div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def category_page(all_lessons):
    cards = '\n'.join(
        f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
        f'<span class="label">{H.escape(x["title"])}</span></a>'
        for x in all_lessons)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{TITLE} — {SHEIKH}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top"><a href="/">→ الرئيسية</a><a href="/ilm-addin-addaruri">↑ علم الدين الضروري</a></nav>
      <header><img src="/logo2.jpg" alt="الشعار" style="display:block;margin:0 auto .8rem;width:100%;max-width:640px;height:auto;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{TITLE}</h1>
        <p class="sub"><a href="{BIO_URL}">{SHEIKH}</a></p>
      </header>
      <div class="audio">
        <div class="alabel">🎧 تلاوة المتن</div>
        <audio controls preload="none" src="/akhdari/audio/akhdari.mp3"></audio>
      </div>
      <div class="section-title">الفصول ({len(all_lessons)})</div>
      <div class="topics">
{cards}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


import glob as _glob
for _f in _glob.glob(str(OUT / '[0-9]*.html')):
    Path(_f).unlink()
for i, d in enumerate(lessons):
    prev = lessons[i - 1] if i > 0 else None
    nxt = lessons[i + 1] if i < len(lessons) - 1 else None
    (OUT / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt, audio=(d['num'] == 1)), encoding='utf-8')
(OUT / 'index.html').write_text(category_page(lessons), encoding='utf-8')
print(f'{len(lessons)} leçons écrites dans {OUT}')
