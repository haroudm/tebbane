#!/usr/bin/env python3
"""Génère « الفيض في بيان أحكام الحيض » (الشيخ طاهر) — 16 leçons Q/R couvrant
les 60 questions du transcript. Non lié (validation)."""
import re
import html as H
import sys
import glob as _glob
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/Ahkam_alhayd_transcripts.md')
OUT = ROOT / 'fayd'
OUT.mkdir(parents=True, exist_ok=True)

BOOK_TITLE = 'الفيض في بيان أحكام الحيض'
AUTHOR = 'الشيخ طاهر'

# ─── ordinaux arabes → numéro ─────────────────────────────────────────────
_ones = ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع', 'العاشر']
_teens = ['الحادي عشر', 'الثاني عشر', 'الثالث عشر', 'الرابع عشر', 'الخامس عشر', 'السادس عشر', 'السابع عشر', 'الثامن عشر', 'التاسع عشر']
_tens = ['العشرون', 'الثلاثون', 'الأربعون', 'الخمسون', 'الستون']
ORD = {}
_n = 1
for w in _ones:
    ORD[w] = _n; _n += 1
for w in _teens:
    ORD[w] = _n; _n += 1
for t in _tens:
    ORD[t] = _n; _n += 10
for base, baseval in [('العشرون', 20), ('الثلاثون', 30), ('الأربعون', 40), ('الخمسون', 50)]:
    for i, w in enumerate(['الحادي', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع'], 1):
        ORD[f'{w} و{base}'] = baseval + i

# ─── 16 leçons : (titre, intervalle de questions) ─────────────────────────
LESSONS = [
    ('المقدمة وأنواع الدماء وتعريف الحيض', (1, 2)),
    ('أنواع الحيض وسن التحيض', (3, 5)),
    ('أقل الحيض وأكثر الحيض إجمالا', (6, 7)),
    ('أنواع النساء وأكثر مدة الحيض', (8, 11)),
    ('أقل الطهر وأكثره', (12, 13)),
    ('الطهر قبل تمام العادة وعلامات الطهر ووقت النظر', (14, 16)),
    ('الملفقة وأحكامها', (17, 20)),
    ('معنى الطهر والغسل وصفته', (21, 24)),
    ('نجاسة دم الحيض وما يحرم على الحائض', (25, 26)),
    ('وطء الحائض (حكمه وكفارته)', (27, 28)),
    ('أحكام الصلاة للحائض', (29, 30)),
    ('أحكام الصوم للحائض', (31, 36)),
    ('أحكام الحج والعمرة', (37, 41)),
    ('أحكام الطلاق والعدة', (42, 45)),
    ('المستحاضة', (46, 53)),
    ('النفاس والخاتمة', (54, 60)),
]


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def clean(s):
    s = re.sub(r'\[موسيقى\]', '', s)
    s = s.replace('**', '')
    s = s.replace('---', '')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def parse_questions():
    text = SRC.read_text(encoding='utf-8')
    # retirer les titres de leçons et lignes auteur/date
    text = re.sub(r'^##\s+[^\n]*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\*\*[^\n]*\*\*\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'^#\s+[^\n]*', '', text, flags=re.MULTILINE)

    pat = re.compile(r'السؤال\s+(' + '|'.join(re.escape(k) for k in ORD) + r')\s*:')
    matches = list(pat.finditer(text))
    qas = []  # list of (num, question, answer)
    for idx, m in enumerate(matches):
        num = ORD[m.group(1)]
        q_start = m.end()
        # fin de la question : premier « ؟ » après le début
        q_end = text.find('؟', q_start)
        if q_end == -1:
            q_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        question = clean(text[q_start:q_end + 1]) if q_end != -1 else clean(text[q_start:])
        # réponse : de la fin de la question jusqu'à la question suivante
        a_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        answer = clean(text[q_end + 1:a_end]) if q_end != -1 else ''
        answer = re.sub(r'^الجواب\s*:\s*', '', answer)
        qas.append((num, question, answer))
    return qas


def build_lessons():
    qas = parse_questions()
    by_num = {q: (q, a) for q, _, a in [(n, q, a) for n, q, a in qas]}
    # reconstruire la liste des (num, question, answer) triée
    qas_sorted = sorted(qas, key=lambda x: x[0])
    out = []
    for title, (lo, hi) in LESSONS:
        items = [(n, q, a) for n, q, a in qas_sorted if lo <= n <= hi]
        out.append({'title': title, 'items': items})
    return out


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
      .qa { background:var(--card); border:1px solid var(--border); border-radius:12px;
        padding:1rem 1.2rem; margin-bottom:1rem; }
      .qa .q { font-weight:700; color:var(--green-dark); margin-bottom:.7rem; padding:.55rem .85rem;
        background:#f4eedd; border-radius:8px; border-inline-start:4px solid var(--gold); line-height:1.9; }
      .qa .a { color:#3a3528; text-align:justify; padding-inline-start:.4rem; }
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
            '  <link rel="icon" href="/favicon.png" type="image/png"></head>\n'
            '  <body>\n'
            '    <div class="frame">\n'
            '      <nav class="top">\n        ' + nav_html + '\n      </nav>\n'
            '      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:72px;width:auto;border-radius:50%;">\n'
            '        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>\n'
            '        <h1>' + H.escape(title) + '</h1>\n'
            '        <p class="sub">' + sub_html + '</p>\n'
            '      </header>\n'
            + body_html + '\n'
            '      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>\n'
            '    </div>\n'
            '  </body>\n'
            '</html>\n')


def lesson_page(idx, lesson, prev_num, nxt_num):
    phtml = f'<a href="{prev_num}.html">← السابق</a>' if prev_num else '<a class="disabled">← السابق</a>'
    nhtml = f'<a href="{nxt_num}.html">التالي →</a>' if nxt_num else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="/fayd/">↑ {H.escape(BOOK_TITLE)}</a>')
    blocks = []
    for num, q, a in lesson['items']:
        blocks.append(f'<div class="qa"><div class="q">السؤال {ar(num)}: {H.escape(q)}</div>'
                      f'<div class="a">{H.escape(a)}</div></div>')
    vnav = (f'      <div class="vnav">\n        {phtml}\n'
            f'        <a href="/fayd/">↑ {H.escape(BOOK_TITLE)}</a>\n'
            f'        {nhtml}\n      </div>')
    body = '      <article>\n' + '\n'.join(blocks) + '\n      </article>'
    return _shell(lesson['title'], f'{H.escape(BOOK_TITLE)} — {H.escape(AUTHOR)}', nav, vnav + '\n' + body)


def index_page(lessons):
    cards = '\n'.join(
        f'<a class="card" href="{i}.html"><span class="dot">{ar(i)}</span>'
        f'<span class="label">{H.escape(l["title"])}</span></a>'
        for i, l in enumerate(lessons, 1))
    nav = f'<a href="/">→ الرئيسية</a>'
    body = f'      <div class="topics">\n{cards}\n      </div>'
    return _shell(BOOK_TITLE, f'{H.escape(AUTHOR)} — {ar(len(lessons))} درسًا', nav, body)


if __name__ == '__main__':
    lessons = build_lessons()
    total_q = sum(len(l['items']) for l in lessons)
    if '--dry-run' in sys.argv:
        print(f'{len(lessons)} leçons, {total_q} questions')
        for i, l in enumerate(lessons, 1):
            qs = [n for n, _, _ in l['items']]
            print(f'  [{i:2d}] {l["title"][:40]:<40} | q {qs[0]}-{qs[-1]} | {len(l["items"])} Q/R')
        sys.exit(0)

    for f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(f).unlink()
    for i, l in enumerate(lessons):
        prev = i if i > 0 else None
        nxt = i + 2 if i + 1 < len(lessons) else None
        (OUT / f'{i+1}.html').write_text(lesson_page(i, l, prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page(lessons), encoding='utf-8')
    print(f'{len(lessons)} leçons ({total_q} questions) écrites dans {OUT}')
