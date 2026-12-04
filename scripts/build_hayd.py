#!/usr/bin/env python3
"""Génère la page de validation (non liée) de « شرح أحكام الحيض والنفاس »
(fiqh malki — الشيخ أحمد). Une seule page listant toutes les leçons proposées,
pour validation avant intégration."""
import re
import html as H
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC = ROOT / 'input' / 'شرح أحكام الحيض والنفاس_الشيخ أحمد.md'
OUT = ROOT / 'fiqh-maliki' / 'hayd-nifas.html'

BOOK_TITLE = 'شرح أحكام الحيض والنفاس'
AUTHOR = 'الشيخ أحمد'
CATEGORY = 'الفقه المالكي'

DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)


text = SRC.read_text(encoding='utf-8')
if text.startswith('\ufeff'):
    text = text[1:]

MATN_RE = re.compile(r'\[قراءة نص\]\s*(.*?)\s*\[نهاية النص\]', re.DOTALL)
parts = MATN_RE.split(text)
# parts[0::2] = sharh/intro, parts[1::2] = matn
matns = [p.strip() for p in parts[1::2]]
sharhs = [p.strip() for p in parts[0::2]]

# ─── découpage en leçons (titre, tranche matn [i:j]) ──────────────────────
LESSONS = [
    ('تعريف الحيض', 0, 3),
    ('أقل الحيض وأكثر الطهر', 3, 5),
    ('أقل الطهر خمسة عشر يومًا', 5, 6),
    ('أكثر الحيض — المبتدأة', 6, 10),
]


def clean(s):
    s = re.sub(r'\*\*+', '', s)
    s = re.sub(r'\[قراءة نص\]|\[نهاية النص\]', '', s)
    s = s.replace('\u00a0', ' ')
    return s


def paragraphs(s):
    """Découpe un bloc de sharh en paragraphes (lignes vides ou phrases)."""
    s = clean(s)
    # lignes non vides
    lines = [re.sub(r'\s+', ' ', ln).strip() for ln in s.split('\n')]
    lines = [ln for ln in lines if ln]
    if not lines:
        return []
    # si le bloc n'a pas de sauts de ligne multiples, on le garde en paragraphes de phrases
    out = []
    for ln in lines:
        # découper les phrases trop longues pour lisibilité
        pieces = re.split(r'(?<=[.؟!])\s+', ln)
        out.extend(p for p in pieces if p)
    return out


def build_lessons():
    data = []
    for title, i, j in LESSONS:
        matn_phrases = [clean(m) for m in matns[i:j]]
        matn = strip_tashkeel(' '.join(matn_phrases))
        matn = re.sub(r'\s+', ' ', matn).strip()
        sharh_paras = []
        for seg in sharhs[i + 1:j + 1]:
            sharh_paras.extend(paragraphs(seg))
        data.append({'title': title, 'matn': matn, 'sharh': sharh_paras})
    return data


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52;
        --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%,#f3ead5 0%,var(--cream) 46%);
        color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2; }
      .frame { max-width:820px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      header { text-align:center; margin-bottom:1.6rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.4rem,4vw,1.9rem); font-weight:700; color:var(--green-dark); line-height:1.7; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .notice { margin:0 0 1.4rem; padding:.8rem 1rem; background:#fff8e6; border:1px solid #ecd9a0;
        border-radius:10px; font-size:.85rem; color:#8a6d1f; text-align:center; }
      .lesson { background:var(--card); border:1px solid var(--border); border-radius:14px;
        padding:1.4rem 1.3rem; margin-bottom:1.4rem; box-shadow:0 1px 2px rgba(90,70,30,.04); }
      .lesson-head { display:flex; align-items:center; gap:.7rem; margin-bottom:.9rem; }
      .lesson-num { flex:0 0 auto; min-width:2.2rem; height:2.2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.85rem; font-weight:700; }
      .lesson-title { font-size:1.2rem; font-weight:700; color:var(--green-dark); }
      .matn { margin:.6rem 0 1rem; padding:1rem 1.2rem; background:#f4eedd; border:1px solid var(--border);
        border-radius:10px; font-weight:700; color:var(--green-dark); text-align:center; font-size:1.1rem; line-height:2.1; }
      .sharh-label { font-size:.9rem; font-weight:600; color:var(--gold); margin-bottom:.4rem; }
      .sharh p { margin:.35rem 0; font-size:1.02rem; text-align:justify; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""


def page(lessons):
    blocks = []
    for n, d in enumerate(lessons, 1):
        paras = '\n'.join(f'<p>{H.escape(p)}</p>' for p in d['sharh'])
        blocks.append(f'''    <div class="lesson">
      <div class="lesson-head"><span class="lesson-num">{ar(n)}</span><span class="lesson-title">{H.escape(d["title"])}</span></div>
      <div class="matn">{H.escape(d["matn"])}</div>
      <div class="sharh-label">الشرح</div>
      <div class="sharh">
{paras}
      </div>
    </div>''')
    body = '\n'.join(blocks)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(BOOK_TITLE)} — {H.escape(AUTHOR)} (مراجعة)</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}
    </style>
  </head>
  <body>
    <div class="frame">
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(BOOK_TITLE)}</h1>
        <p class="sub">{H.escape(AUTHOR)} — {H.escape(CATEGORY)}</p>
      </header>
      <div class="notice">صفحة مراجعة غير مرتبطة بالموقع — للتحقق من تقسيم الدروس قبل الإدماج.</div>
{body}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


if __name__ == '__main__':
    lessons = build_lessons()
    OUT.write_text(page(lessons), encoding='utf-8')
    print(f'{len(lessons)} leçons → {OUT}')
    for n, d in enumerate(lessons, 1):
        print(f'  [{n}] {d["title"]}  (matn {len(d["matn"])}c, sharh {len(d["sharh"])} parag.)')
