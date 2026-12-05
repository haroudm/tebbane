#!/usr/bin/env python3
"""Génère « مختصر شعب الإيمان » (البيهقي — اختصار القزويني) — 15 leçons
thématiques regroupant les 77 شعب. Tachkeel conservé, titres sans tachkeel,
notes de référence conservées. Non lié (validation)."""
import re
import html as H
import sys
import glob as _glob
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC = [p for p in Path('/media/malek/DONNEES/pydev/ocr/data_out').iterdir()
       if 'شعب' in p.name][0]
OUT = ROOT / 'shuab'
OUT.mkdir(parents=True, exist_ok=True)

BOOK_TITLE = 'مختصر شعب الإيمان'
AUTHOR = 'الحافظ البيهقي — اختصار أبي القاسم القزويني'

DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIAC.sub('', s)


# ─── ordinaux 1..77 ───────────────────────────────────────────────────────
_ones = ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع', 'العاشر']
_teens = ['الحادي عشر', 'الثاني عشر', 'الثالث عشر', 'الرابع عشر', 'الخامس عشر', 'السادس عشر', 'السابع عشر', 'الثامن عشر', 'التاسع عشر']
_tens = ['العشرون', 'الثلاثون', 'الأربعون', 'الخمسون', 'الستون', 'السبعون']
ORD = []
_num = {}
_n = 1
for w in _ones:
    ORD.append(w); _num[w] = _n; _n += 1
for w in _teens:
    ORD.append(w); _num[w] = _n; _n += 1
for t in _tens:
    ORD.append(t); _num[t] = _n; _n += 10
for base, bv in [('العشرون', 20), ('الثلاثون', 30), ('الأربعون', 40), ('الخمسون', 50), ('الستون', 60)]:
    for i, w in enumerate(['الحادي', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع'], 1):
        ORD.append(f'{w} و{base}'); _num[f'{w} و{base}'] = bv + i
for i, w in enumerate(['الحادي', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع'], 1):
    ORD.append(f'{w} والسبعون'); _num[f'{w} والسبعون'] = 70 + i

# ─── 15 leçons thématiques : (titre, intervalle de شعب) ──────────────────
LESSONS = [
    ('أركان الإيمان', (1, 6)),
    ('البعث والجزاء', (7, 9)),
    ('محبة الله والتوكل', (10, 13)),
    ('محبة النبي وتعظيمه', (14, 15)),
    ('طلب العلم وتعظيم القرآن', (16, 19)),
    ('العبادات', (20, 25)),
    ('الجهاد', (26, 29)),
    ('العتق والكفارات والعقود', (30, 32)),
    ('حفظ الجوارح', (33, 39)),
    ('تحريم المحرمات', (40, 45)),
    ('التوبة والقرابين', (46, 48)),
    ('الاجتماع والعدل', (49, 53)),
    ('الأخلاق والبر', (54, 62)),
    ('حقوق المسلمين', (63, 69)),
    ('الفضائل', (70, 77)),
]

EVIDENCE_RE = re.compile(r'\s*ل(?:قوله|قول|حديث|آية|الآية)\b')


def is_run_header(s):
    t = s.replace('**', '').strip()
    if 'مختصر شعب الإيمان' in t and len(t) < 45:
        return True
    return False


PAGE = re.compile(r'^[-–]?\s*[0-9٠-٩]{1,4}\s*[-–]?$')
FOOTNOTE = re.compile(r'^\(([0-9٠-٩۰-۹]{1,3})\)')


def parse_chapters():
    text = SRC.read_text(encoding='utf-8')
    lines = text.splitlines()
    stripped = [strip_tashkeel(ln) for ln in lines]

    pat = re.compile(r'^\s*(' + '|'.join(re.escape(o) for o in ORD) + r')\s*[:.]\s*(.*)$')
    title_at = {}
    for i, s in enumerate(stripped):
        m = pat.match(s)
        if m:
            title_at[i] = (_num[m.group(1)], m.group(2))

    def d2int(s):
        t = s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789'))
        return int(t) if t.isdigit() else 0

    chapters = {}
    current = None
    page_markers = []  # (num, chapter_num) pour la page courante
    cur_note = None    # {'owner': num, 'text': str}

    def finalize():
        nonlocal cur_note
        if cur_note and cur_note['owner'] in chapters:
            chapters[cur_note['owner']]['notes'].append(cur_note['text'])
        cur_note = None

    for i, raw in enumerate(lines):
        s = raw.strip()
        if i in title_at:
            finalize()
            num, tail = title_at[i]
            current = num
            if num not in chapters:
                name = re.split(r'\s*ل(?:قوله|قول|حديث|آية|الآية)\b|\s*﴿', tail)[0].strip()
                name = strip_tashkeel(name)
                name = re.sub(r'[\(\[]\s*[0-9٠-٩۰-۹]+\s*[\)\]]', '', name)
                name = re.sub(r'\s+ل\s*$', '', name).strip()
                chapters[num] = {'num': num, 'name': name, 'content': [], 'notes': []}
            continue
        if not s:
            continue
        if is_run_header(s) or PAGE.match(s):
            finalize()
            page_markers = []
            continue
        if s in ('---', '---|---|---'):
            continue
        fm = FOOTNOTE.match(s)
        if fm:
            finalize()
            n = d2int(fm.group(1))
            owner = None
            for (mn, ch) in page_markers:
                if mn == n:
                    owner = ch
            if owner is None and current is not None:
                owner = current
            if owner is not None:
                cur_note = {'owner': owner, 'text': s}
            continue
        if cur_note is not None and re.search(r'[\u0621-\u064a]', s):
            cur_note['text'] = cur_note['text'] + ' ' + s
            continue
        if current is not None and current in chapters:
            chapters[current]['content'].append(s)
            for m in re.finditer(r'\(([0-9٠-٩۰-۹]{1,3})\)', s):
                page_markers.append((d2int(m.group(1)), current))
    finalize()
    return [chapters[n] for n in sorted(chapters)]


def clean_para(s):
    s = s.replace('**', '')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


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
      .shuba { background:var(--card); border:1px solid var(--border); border-radius:12px;
        padding:1rem 1.2rem; margin-bottom:1rem; }
      .shuba .num { display:inline-block; min-width:2rem; height:2rem; line-height:2rem; text-align:center;
        background:var(--green); color:#fff; border-radius:50%; font-size:.8rem; margin-inline-end:.5rem; }
      .shuba .name { font-weight:700; color:var(--green-dark); font-size:1.05rem; }
      .shuba .body { margin-top:.5rem; text-align:justify; }
      .shuba .notes { margin-top:.5rem; font-size:.85rem; color:#7a6f58; border-top:1px dashed var(--border);
        padding-top:.4rem; }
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
            '      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">\n'
            '        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>\n'
            '        <h1>' + H.escape(title) + '</h1>\n'
            '        <p class="sub">' + sub_html + '</p>\n'
            '      </header>\n'
            + body_html + '\n'
            '      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>\n'
            '    </div>\n'
            '  </body>\n'
            '</html>\n')


def lesson_page(idx, lesson, chapters, prev_num, nxt_num):
    phtml = f'<a href="{prev_num}.html">← السابق</a>' if prev_num else '<a class="disabled">← السابق</a>'
    nhtml = f'<a href="{nxt_num}.html">التالي →</a>' if nxt_num else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="/shuab/">↑ {H.escape(BOOK_TITLE)}</a>')
    lo, hi = lesson[1]
    blocks = []
    for ch in chapters:
        if lo <= ch['num'] <= hi:
            body = clean_para(' '.join(ch['content']))
            notes = '\n'.join(f'<div>{H.escape(clean_para(n))}</div>' for n in ch['notes'])
            notes_html = f'<div class="notes">{notes}</div>' if notes else ''
            blocks.append(
                f'<div class="shuba"><div><span class="num">{ar(ch["num"])}</span>'
                f'<span class="name">{H.escape(ch["name"])}</span></div>'
                f'<div class="body">{H.escape(body)}</div>{notes_html}</div>')
    vnav = (f'      <div class="vnav">\n        {phtml}\n'
            f'        <a href="/shuab/">↑ {H.escape(BOOK_TITLE)}</a>\n'
            f'        {nhtml}\n      </div>')
    body_html = '      <article>\n' + '\n'.join(blocks) + '\n      </article>'
    return _shell(lesson[0], f'{H.escape(BOOK_TITLE)} — {H.escape(AUTHOR)}', nav, vnav + '\n' + body_html)


def index_page(lessons):
    cards = '\n'.join(
        f'<a class="card" href="{i}.html"><span class="dot">{ar(i)}</span>'
        f'<span class="label">{H.escape(l[0])}</span></a>'
        for i, l in enumerate(lessons, 1))
    nav = f'<a href="/">→ الرئيسية</a>'
    body = f'      <div class="topics">\n{cards}\n      </div>'
    return _shell(BOOK_TITLE, f'{H.escape(AUTHOR)} — {ar(len(lessons))} درسًا', nav, body)


if __name__ == '__main__':
    chapters = parse_chapters()
    if '--dry-run' in sys.argv:
        print(f'{len(chapters)} شعب détectées')
        for ch in chapters:
            print(f"  {ch['num']:2d}: {ch['name'][:45]}")
        sys.exit(0)

    for f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(f).unlink()
    for i, lesson in enumerate(LESSONS):
        prev = i if i > 0 else None
        nxt = i + 2 if i + 1 < len(LESSONS) else None
        (OUT / f'{i+1}.html').write_text(lesson_page(i, lesson, chapters, prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page(LESSONS), encoding='utf-8')
    print(f'{len(LESSONS)} leçons ({len(chapters)} شعب) écrites dans {OUT}')
