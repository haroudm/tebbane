#!/usr/bin/env python3
"""Génère la catégorie « دروس العقيدة الطحاوية » (une leçon par آية/بيت من متن
« الدرة البهية في حل ألفاظ العقيدة الطحاوية ») — découpage fin : chaque occurrence
de « قال المؤلف رحمه الله » (ou variante) donne une leçon séparée, même courte.

Attribution : شرح الشيخ بن يوسف — الدروس الشيخ غانم."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/الدرة البهية-texte.txt')
OUT = Path('/media/malek/DONNEES/pydev/tebbane/tahawiyya')
OUT.mkdir(parents=True, exist_ok=True)

# ─── Lecture ───────────────────────────────────────────────────────────────
lines = SRC.read_text(encoding='utf-8').splitlines()
if lines and lines[0].startswith('\ufeff'):
    lines[0] = lines[0][1:]

# ─── Points de découpe ─────────────────────────────────────────────────────
# 1) chaque « قال المؤلف … » (le texte du متن) est une leçon
splits = [i for i, ln in enumerate(lines) if re.match(r'^قال المؤلف', ln.strip())]

# 2) vers de متن dont le marqueur « قال المؤلف » a été perdu par l'OCR :
#    un en-tête « الدرس … » suivi d'un vers (pas « قال المؤلف ») lui-même suivi
#    d'un signal de شرح (الشرح / معناهُ / أي / قوله / هذا).
for i, ln in enumerate(lines):
    if not re.match(r'^الدرس ', ln.strip()):
        continue
    j = i + 1
    while j < len(lines) and not lines[j].strip():
        j += 1
    if j >= len(lines):
        continue
    nxt = lines[j].strip()
    if nxt.startswith('قال المؤلف'):
        continue
    k = j + 1
    while k < len(lines) and not lines[k].strip():
        k += 1
    if k < len(lines) and re.match(r'^(الشرح|معناهُ?|أي |قوله |هذا )', lines[k].strip()):
        splits.append(j)

splits = sorted(set(splits))

# ─── Préambule (titre + auteur + discours d'ouverture) ────────────────────
preamble = lines[:splits[0]]
intro = []
seen_lesson = False
for ln in preamble:
    s = ln.strip()
    if not s:
        continue
    if re.match(r'^الدرس ', s):
        seen_lesson = True
        continue
    if not seen_lesson:
        continue  # page de titre / auteur
    intro.append(s)

# ─── Segments (une leçon chacun) ───────────────────────────────────────────
segments = []
for idx, pos in enumerate(splits):
    end = splits[idx + 1] if idx + 1 < len(splits) else len(lines)
    segments.append(lines[pos:end])


def _clip(t):
    t = t.strip()
    if len(t) > 90:
        t = t[:87].rstrip() + '…'
    return t or '…'


def verse_title(seg):
    """Titre de la leçon : le texte du متن (entre parenthèses) — uniquement sur la
    première ligne (le vers y est toujours), sinon la ligne parenthétique qui suit
    (cas du début « قال المؤلف أبو جعفر »), sinon la première ligne elle-même."""
    first = seg[0].strip()
    m = re.search(r'\((.*?)\)', first)
    if m:
        t = m.group(1).strip()
        if t and t != 'بسم الله الرحمن الرحيم':
            return _clip(t)
    for ln in seg[1:4]:
        s = ln.strip()
        if s.startswith('(') and s.endswith(')'):
            t = s[1:-1].strip()
            if t and t != 'بسم الله الرحمن الرحيم':
                return _clip(t)
    t = re.sub(r'^قال المؤلف.*?[:：]?\s*', '', first)
    return _clip(t)


lessons = []
for n, seg in enumerate(segments, start=1):
    body = []
    if n == 1:
        body.extend(intro)  # discours d'ouverture du الشيخ غانم en tête de la 1re leçon
    body.extend(seg)
    title = verse_title(seg)
    if n == 1:
        title = 'مقدمة — ' + title
    lessons.append({'num': n, 'title': title, 'body': body})

# ─── Conversion en HTML ────────────────────────────────────────────────────
def body_to_html(body):
    out = []
    for idx, p in enumerate(body):
        s = p.strip()
        if not s:
            continue
        if re.match(r'^الدرس ', s):  # anciens repères de regroupement, plus pertinents
            continue
        esc = H.escape(s)
        # le vers (première ligne + lignes parenthétiques qui suivent) en gras
        if idx == 0 or s.startswith('('):
            out.append(f'<p class="verse">{esc}</p>')
        else:
            out.append(f'<p>{esc}</p>')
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
      .vnav select { font-family:inherit; font-size:1rem; padding:.3rem .5rem; border:1px solid #d8d2c4;
        border-radius:8px; background:#fff; max-width:14rem; }
      article { font-size:1.08rem; text-align:justify; }
      article p { margin:.5rem 0; }
      article p.verse { font-weight:700; color:var(--green-dark); font-size:1.12rem; }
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


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def lesson_page(d, prev, nxt, all_lessons):
    opts = '\n'.join(
        f'<option value="{x["num"]}">الدرس {ar(x["num"])} — {H.escape(x["title"][:40])}</option>'
        for x in all_lessons)
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>الدرس {ar(d["num"])} — {H.escape(d["title"][:60])} — موقع الشيخ العربي التبّان</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}
    </style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="../">→ الرئيسية</a>
        <a href="../aqeedah">↑ العقيدة</a>
        <a href="./">↑ العقيدة الطحاوية</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:72px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(d["title"])}</h1>
        <p class="sub">الدرس {ar(d["num"])} من {ar(len(all_lessons))}</p>
      </header>
      <div class="vnav">
        {prev_html}
        <select onchange="if(this.value)location.href=this.value+'.html';">
          <option value="{d['num']}" selected>الدرس {ar(d['num'])}</option>
{opts}
        </select>
        {next_html}
      </div>
      <article>
{body_to_html(d["body"])}
      </article>
      <div class="vnav" style="position:static;">
        {prev_html}
        <a href="./">↑ العقيدة الطحاوية</a>
        {next_html}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def category_page(all_lessons):
    cards = '\n'.join(
        f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
        f'<span class="label">{H.escape(x["title"])}<span class="sub">الدرس {ar(x["num"])}</span></span></a>'
        for x in all_lessons)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>دروس العقيدة الطحاوية — موقع الشيخ العربي التبّان رحمه الله</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}
    </style>
  </head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="../">→ الرئيسية</a>
        <a href="../aqeedah">↑ العقيدة ←</a>
      </nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>دروس العقيدة الطحاوية</h1>
        <p class="sub">شرح الشيخ بن يوسف — الدروس: الشيخ غانم</p>
      </header>
      <div class="section-title">الدروس ({len(all_lessons)})</div>
      <div class="topics">
{cards}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


# ─── Écriture ──────────────────────────────────────────────────────────────
for i, d in enumerate(lessons):
    prev = lessons[i - 1] if i > 0 else None
    nxt = lessons[i + 1] if i < len(lessons) - 1 else None
    (OUT / f"{d['num']}.html").write_text(lesson_page(d, prev, nxt, lessons), encoding='utf-8')
(OUT / 'index.html').write_text(category_page(lessons), encoding='utf-8')
print(f'{len(lessons)} leçons écrites dans {OUT}')
