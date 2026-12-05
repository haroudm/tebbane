#!/usr/bin/env python3
"""Génère la catégorie « تفاسير » (tafaaseer) à partir du livre
« أنس المتقين ولذة العابدين » (OnsoulMoutakkeen) : découpage fin par sourate."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/books/OnsoulMoutakkeen.rtf')
OUT = Path('/media/malek/DONNEES/pydev/tebbane/tafaaseer')
OUT.mkdir(parents=True, exist_ok=True)

# ─── Normalisation ─────────────────────────────────────────────────────────
DIAC = str.maketrans({c: None for c in 'ًٌٍَُِّْٰ'})
def normalize(s):
    return s.translate(DIAC).replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي')

# en-têtes/pieds de page (titre principal + sous-titres de chaque sourate)
RUNNING_KEYS = ['انس المتقين', 'الروض الانف', 'اتحاف المؤمنين', 'الحاف المؤمنين',
                'ابحاف المؤمنين', 'فتح المنان', 'الجواهر اللامعة', 'تنوير المدارك']
PAGE = re.compile(r'^[٠-٩0-9۰-۹]{1,3}$')

def is_basmala(ln):
    n = normalize(ln.strip())
    return n.startswith('بسم الله') or n.startswith('باسم الله')

def is_running(ln):
    n = normalize(ln.strip())
    if not n or len(n) > 60:
        return False
    return any(normalize(k) in n for k in RUNNING_KEYS)

# ─── Sections (découpage par sourate) ─────────────────────────────────────
SECTIONS = [
    {'num': 1, 'label': 'سورة الكهف', 'title': 'تفسير سورة الكهف — الروض الأنف',
     'start_marker': r'سورة الكهف\s*:\s*خصائصها'},
    {'num': 2, 'label': 'سورة يس', 'title': 'تفسير سورة يس — إتحاف المؤمنين',
     'start_marker': r'سورة يس\s*:\s*خصائصها'},
    {'num': 3, 'label': 'سورة الرحمن', 'title': 'تفسير سورة الرحمن — فتح المنان',
     'start_marker': r'سورة الرحمن\s*:\s*خصائصها'},
    {'num': 4, 'label': 'سورة الواقعة', 'title': 'تفسير سورة الواقعة — الجواهر اللامعة',
     'start_marker': r'سورة الواقعة\s*:\s*خصائصها'},
    {'num': 5, 'label': 'سورة الملك', 'title': 'تفسير سورة الملك — تنوير المدارك',
     'start_marker': r'سورة الملك\s*:\s*خصائصها'},
]

# ─── Lecture et découpe ────────────────────────────────────────────────────
lines = SRC.read_text(encoding='utf-8').splitlines()

# limite de fin : l'index (الفهرس) en fin de fichier
end_marker = None
for i, ln in enumerate(lines):
    if normalize(ln.strip()) == 'الفهرس' and i > 10000:
        end_marker = i
        break
if end_marker is None:
    end_marker = len(lines)

# positions des sections (uniquement dans le corps, avant l'index)
starts = []
for i, ln in enumerate(lines[:end_marker]):
    s = ln.strip()
    for sec in SECTIONS:
        if re.search(sec['start_marker'], s):
            starts.append((i, sec))
            break

def section_range(idx):
    start = starts[idx][0]
    end = starts[idx + 1][0] if idx + 1 < len(starts) else end_marker
    # arrêter à la ligne « تم تفسير » de cette sourate (sinon la page de titre
    # de la sourate suivante est absorbée)
    for i in range(start, end):
        if 'تم تفسير' in lines[i]:
            end = i + 1
            break
    return start, end

# ─── Nettoyage + conversion ────────────────────────────────────────────────
HEADING = re.compile(r'^(فصل|باب|مبحث|خاتمة|تفسير|وقت|فضل|خصائص|مقدمة|مناسبة|مسألة|فائدة|لطيفة|سورة\s+\S+\s*:)\b')
def inline(s):
    s = H.escape(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\(\s*[٠-٩0-9]+\s*\)', '', s)
    return s

def clean_and_convert(raw_lines):
    # 1) retirer en-têtes, numéros de page, basmala
    clean = []
    for ln in raw_lines:
        s = ln.strip()
        if not s:
            clean.append('')
            continue
        if PAGE.match(s):
            continue
        if is_running(s):
            continue
        if is_basmala(s):
            continue
        clean.append(s)
    # 2) regrouper en paragraphes, en séparant les titres (lignes courtes)
    blocks = []
    buf = []
    def flush():
        if buf:
            blocks.append(('p', ' '.join(buf)))
            buf.clear()
    for ln in clean:
        if not ln:
            flush()
        elif len(ln) <= 70 and HEADING.match(ln.translate(DIAC)):
            flush()
            blocks.append(('h3', ln))
        else:
            buf.append(ln)
    flush()
    # 3) convertir
    out = []
    for kind, txt in blocks:
        if kind == 'h3':
            out.append(f'<h3>{inline(txt)}</h3>')
        else:
            out.append(f'<p>{inline(txt)}</p>')
    return '\n'.join(out)

# ─── CSS (commun) ─────────────────────────────────────────────────────────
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
      h1 { margin:.6rem 0 0; font-size:clamp(1.5rem,4vw,2rem); font-weight:700; color:var(--green-dark); line-height:1.5; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap;
        padding:.6rem .8rem; margin-bottom:1.2rem; border:1px solid var(--border); border-radius:10px;
        background:var(--card); position:sticky; top:0; z-index:10; }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none;
        background:var(--green); color:#fff; border-radius:8px; }
      .vnav a:hover { background:var(--green-dark); }
      .vnav a.disabled { background:#c9c0a8; pointer-events:none; }
      .vnav select { font-family:inherit; font-size:1rem; padding:.3rem .5rem; border:1px solid #d8d2c4;
        border-radius:8px; background:#fff; max-width:11rem; }
      article { font-size:1.08rem; text-align:justify; }
      article h3 { color:var(--green-dark); font-size:1.15rem; margin:1.3rem 0 .4rem; }
      article p { margin:.5rem 0; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold);
        display:flex; align-items:center; gap:.6rem; }
      .section-title::after { content:''; flex:1; height:1px; background:var(--border); }
      .topics { display:grid; gap:.8rem; }
      .card { display:flex; align-items:center; gap:.8rem; padding:.9rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; width:2rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.8rem; }
      .card .label { font-size:1.02rem; font-weight:600; }
      .card .sub { display:block; font-size:.8rem; font-weight:400; color:#7a6f58; }
"""

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

# ─── Construction des données ──────────────────────────────────────────────
data = []
for idx, sec in enumerate(SECTIONS):
    start, end = section_range(idx)
    body = clean_and_convert(lines[start:end])
    data.append({'num': sec['num'], 'label': sec['label'], 'title': sec['title'], 'body': body})
    print(f"{sec['num']} | {sec['label']} | {sec['title']} | lignes {start+1}-{end}")

# ─── Pages HTML ────────────────────────────────────────────────────────────
def lesson_page(d, prev, nxt, all_lessons):
    opts = '\n'.join(f'<option value="{x["num"]}">{x["label"]}</option>' for x in all_lessons)
    prev_html = f'<a href="{prev["num"]}.html">← السابقة</a>' if prev else '<a class="disabled">← السابقة</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالية →</a>' if nxt else '<a class="disabled">التالية →</a>'
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(d["title"])} — موقع الشيخ العربي التبّان</title>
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
        <a href="./">↑ تفاسير</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:72px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(d["title"])}</h1>
        <p class="sub">{d["label"]}</p>
      </header>
      <div class="vnav">
        {prev_html}
        <select onchange="if(this.value)location.href=this.value+'.html';">
          <option value="{d['num']}" selected>{d['label']}</option>
{opts}
        </select>
        {next_html}
      </div>
      <article>
{d['body']}
      </article>
      <div class="vnav" style="position:static;">
        {prev_html}
        <a href="./">↑ تفاسير</a>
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
        f'<span class="label">{H.escape(x["title"])}<span class="sub">{x["label"]}</span></span></a>'
        for x in all_lessons)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>تفاسير — موقع الشيخ العربي التبّان رحمه الله</title>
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
        <a href="../mushaf">مصحف ورش ←</a>
      </nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>تفاسير</h1>
        <p class="sub">أنس المتقين ولذة العابدين — {len(all_lessons)} دروس</p>
      </header>
      <div class="section-title">الدروس</div>
      <div class="topics">
{cards}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''

# ─── Écriture ──────────────────────────────────────────────────────────────
for i, d in enumerate(data):
    prev = data[i - 1] if i > 0 else None
    nxt = data[i + 1] if i < len(data) - 1 else None
    (OUT / f"{d['num']}.html").write_text(lesson_page(d, prev, nxt, data), encoding='utf-8')
(OUT / 'index.html').write_text(category_page(data), encoding='utf-8')
print(f'\n{len(data)} pages écrites dans {OUT}')
