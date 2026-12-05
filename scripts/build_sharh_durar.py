#!/usr/bin/env python3
"""Génère les leçons de « شرح الدرر اللوامع » (تفريغ سلسلة الفوزان) — une leçon par بيت."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/1059623059-09-تفريغ-سلسلة-شرح-الدرر-اللوامع_ocr_deepseek.md')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'sharh-al-durar-al-lawami'
OUT.mkdir(parents=True, exist_ok=True)

SHEIKH = 'الإمام ابن بَرِّي'
SERIES = 'شرح الدرر اللوامع في أصل مقرأ الإمام نافع'

# ─── أبيات ce المجلس (٩) : أحكام الهمز ─────────────────────────────────────
VERSES = [
    "الْقَوْلُ فِي التَّحْقِيقِ وَالتَّسْهِيلِ • لِلْهَمْزِ وَالْإِسْقَاطِ وَالتَّبْدِيلِ",
    "وَالْهَمْزُ فِي النُّطْقِ بِهِ تَكَلُّفُ • فَسَهِّلُوهُ تَارَةً وَحَذْفُوا",
    "وَأَبْدَلُوهُ حَرْفَ مَدٍّ مَحْضَا • وَتَقْلُبُوهُ لِلسُّكُونِ رَفْضَا",
    "فَنَافِعٌ سَهَّلَ أُخْرَى الْهَمْزَتَيْنِ • بِحِكْمَةٍ فَهِيَ بِذَاكَ بَيْنَ بَيْنَ",
    "لَكِنَّ فِي الْمَفْتُوحَتَيْنِ أُبْدِلَتْ • عَنْ أَهْلِ مِصْرَ أَلِفًا وَمُكِّنَتْ",
    "وَمَدَّ قَالُوْنَ لِنَا تَسْهَلَا • وَالْخُلْفُ فِي أُشْهِدُوا لِيَفْصِلَا",
    "وَحَيْثُ تَلْتَقِي ثَلَاثُ هَمَزَاتٍ • وَفِي أَئِمَّةٍ لِنَقْلِ الحَرَكَةِ",
]

SECTIONS = [
    ("أحكام الهمز", 0, 3),
    ("أحكام الهمز المزدوج", 3, 6),
    ("الحكم عند التقاء ثلاث همزات", 6, 7),
]

# ─── lecture + extraction du شرح ───────────────────────────────────────────
def _strip(s):
    return ''.join(c for c in s if not ('\u064b' <= c <= '\u0652' or '\u0653' <= c <= '\u065f' or c == '\u0670' or '\u06d6' <= c <= '\u06ed' or c == '\u0640'))


# diacritiques (harakat/tachkeel) à retirer de l'affichage du matn
DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)

def _norm(s):
    s = _strip(s)
    for a, b in [('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ء', 'ا'), ('ؤ', 'و'), ('ئ', 'ي'), ('ى', 'ي'), ('ة', 'ه')]:
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()

def clean_verse_text(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = s.replace('&nbsp;', ' ')
    s = s.replace('\\*\\*\\*', ' • ')
    s = s.replace('***', ' • ')
    s = s.replace('*', '')
    s = re.sub(r'\s+', ' ', s).strip()
    return s

lines = SRC.read_text(encoding='utf-8').splitlines()

# positions des versets : lignes « > » (citations du متن)
quote_idx = [i for i, ln in enumerate(lines) if ln.strip().startswith('>')]
print('citations > trouvées:', len(quote_idx))

# mapper chaque citation à un بيت canonique (7) ; la citation 4 est en double
canon = [_norm(v) for v in VERSES]
mapping = []  # (canon_index, source_line_index)
for qi in quote_idx:
    txt = clean_verse_text(lines[qi].lstrip('>').strip('*').strip())
    tn = _norm(txt)
    # trouver le canon le plus proche
    best = None
    for ci, cv in enumerate(canon):
        if tn == cv or (len(tn) > 20 and tn[:15] == cv[:15]):
            best = ci
            break
    if best is None:
        # fallback : similarité
        best = min(range(len(canon)), key=lambda ci: -len(set(tn.split()) & set(canon[ci].split())))
    mapping.append((best, qi))

# dédupliquer (garder la première occurrence, fusionner le شرح)
verse_start = {}   # canon_index -> first source line
for ci, qi in mapping:
    if ci not in verse_start:
        verse_start[ci] = qi

PAGE = re.compile(r'^[٠-٩0-9]{1,3}$')

def clean_sharh(block):
    out = []
    for raw in block:
        s = raw.strip()
        if not s:
            continue
        if PAGE.match(s):
            continue
        if s.startswith('#'):
            continue
        if s.startswith('>'):
            continue  # la citation du متن sera affichée séparément
        if re.match(r'^\*\*?(الحمد لله|بسم الله|أما بعد|حياكم|نواصل|بسم الله الرحمن)', s):
            continue
        # retirer le markdown résiduel
        s = re.sub(r'<[^>]+>', '', s)
        s = s.replace('&nbsp;', ' ')
        s = s.replace('\\*\\*\\*', '')
        s = s.replace('***', '')
        s = re.sub(r'[*_]{2,}', '', s)
        s = s.strip()
        if s:
            out.append(s)
    return out

# construire les leçons
lessons = []
sorted_idx = sorted(verse_start.keys())
for pos, ci in enumerate(sorted_idx):
    start = verse_start[ci]
    end = verse_start[sorted_idx[pos + 1]] if pos + 1 < len(sorted_idx) else len(lines)
    sharh_block = lines[start + 1:end]
    sharh = clean_sharh(sharh_block)
    bab = next((t for t, s, e in SECTIONS if s <= ci < e), '')
    lessons.append({'num': ci + 1, 'verse': VERSES[ci], 'bab': bab, 'sharh': sharh})

# réordonner par numéro
lessons.sort(key=lambda d: d['num'])
print(f'{len(lessons)} leçons')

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
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.9; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap; padding:.6rem .8rem; margin-bottom:1rem; border:1px solid #e5e0d4; border-radius:10px; background:#fff; }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none; background:var(--green); color:#fff; border-radius:8px; }
      .vnav a.disabled { opacity:.4; pointer-events:none; }
      article { font-size:1.08rem; text-align:justify; }
      .matn { margin:1rem 0; padding:1.2rem 1.2rem; background:#eef3fd; border:1px solid #c6d5f0; border-radius:10px; font-weight:600; color:#1d4ed8; font-size:1.3rem; text-align:center; line-height:2.1; }
      .sharh { color:#44403c; }
      .sharh p { margin:.6rem 0; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold); }
      .topics { display:grid; grid-template-columns:1fr; gap:.5rem; }
      .card { display:flex; gap:.7rem; align-items:center; background:var(--card); border:1px solid var(--border); border-radius:12px; padding:.6rem .9rem; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .dot { flex:0 0 auto; width:1.8rem; height:1.8rem; display:flex; align-items:center; justify-content:center; border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; }
      .card .label { font-weight:600; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""

def sharh_html(d):
    if not d['sharh']:
        return ''
    # joindre les lignes en paragraphes (coupure aux fins de phrase)
    paras = []
    buf = []
    for s in d['sharh']:
        buf.append(s)
        if s.endswith(('.', '؟', '!', ':', '؛')):
            paras.append(' '.join(buf))
            buf = []
    if buf:
        paras.append(' '.join(buf))
    return '\n'.join(f'<p>{H.escape(p)}</p>' for p in paras)


def lesson_page(d, prev, nxt):
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(d["verse"][:50])} — {SERIES} — {SHEIKH}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
        <a href="/sharh-al-durar-al-lawami/">↑ شرح الدرر اللوامع</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:72px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(d["verse"])}</h1>
        <p class="sub">{H.escape(d["bab"])} — {SHEIKH}</p>
      </header>
      <div class="vnav">{prev_html}<a href="/sharh-al-durar-al-lawami/">↑ الفهرس</a>{next_html}</div>
      <article>
        <div class="matn">{H.escape(strip_tashkeel(d["verse"]))}</div>
        <div class="sharh">{sharh_html(d)}</div>
      </article>
      <div class="vnav" style="position:static;">{prev_html}<a href="/sharh-al-durar-al-lawami/">↑ الفهرس</a>{next_html}</div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def category_page(all_lessons):
    groups = []
    for d in all_lessons:
        if not groups or groups[-1][0] != d['bab']:
            groups.append([d['bab'], [d]])
        else:
            groups[-1][1].append(d)
    parts = []
    for bab, lst in groups:
        cards = '\n'.join(
            f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
            f'<span class="label">{H.escape(x["verse"])}</span></a>'
            for x in lst)
        parts.append(f'<div class="section-title">{H.escape(bab)} ({len(lst)})</div>\n<div class="topics">\n{cards}\n</div>')
    body = '\n'.join(parts)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{SERIES} — {SHEIKH}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  </head>
  <body>
    <div class="frame">
      <nav class="top"><a href="/">→ الرئيسية</a></nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{SERIES}</h1>
        <p class="sub">المجلس (٩) — أحكام الهمز — {SHEIKH}</p>
      </header>
      {body}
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
    (OUT / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt), encoding='utf-8')
(OUT / 'index.html').write_text(category_page(lessons), encoding='utf-8')
print(f'{len(lessons)} leçons écrites dans {OUT}')
