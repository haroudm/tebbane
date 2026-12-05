#!/usr/bin/env python3
"""Génère le موطأ (Muwatta de l'imam Malik, riwaya Yahya ibn Yahya) — une leçon
par hadith. Matn = isnad + matn (tachkeel conservé), notes de bas de page
colorées : vert = variantes de manuscrits, bleu = notes explicatives.
Page(s) non liées pour validation."""
import re
import html as H
import json
import sys
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC = [p for p in Path('/media/malek/DONNEES/pydev/ocr/data_out').iterdir()
       if 'موط' in p.name][0]
OUT = ROOT / 'muwatta'
OUT.mkdir(parents=True, exist_ok=True)

BOOK_TITLE = 'الموطأ'
AUTHOR = 'الإمام مالك بن أنس — رواية يحيى بن يحيى الليثي'

# ─── les 45 livres (ligne de début 1-indexée, titre) ──────────────────────
BOOKS = [
    (23, 'كتاب وقوت الصلاة'),
    (564, 'كتاب الطهارة'),
    (2139, 'كتاب الصلاة'),
    (3146, 'كتاب السهو'),
    (3164, 'كتاب الجمعة'),
    (3462, 'كتاب الصلاة في رمضان'),
    (3566, 'كتاب صلاة الليل'),
    (3886, 'كتاب صلاة الجماعة'),
    (4321, 'كتاب قصر الصلاة'),
    (5332, 'كتاب العيدين'),
    (5469, 'كتاب صلاة الخوف'),
    (5669, 'كتاب الاستسقاء'),
    (5737, 'كتاب القبلة'),
    (5893, 'كتاب القرآن'),
    (6441, 'كتاب الجنائز'),
    (7243, 'كتاب الزكاة'),
    (9219, 'كتاب الصيام'),
    (10259, 'كتاب ليلة القدر'),
    (10386, 'كتاب الاعتكاف'),
    (10693, 'كتاب الحج'),
    (14716, 'كتاب الجهاد'),
    (15739, 'كتاب الضحايا'),
    (15991, 'كتاب العقيقة'),
    (16087, 'كتاب الذبائح'),
    (16192, 'كتاب الصيد'),
    (16457, 'كتاب النذور'),
    (16964, 'كتاب الفرائض'),
    (17729, 'كتاب العتاقة والولاء'),
    (18339, 'كتاب المكاتب'),
    (19153, 'كتاب التدبير'),
    (19487, 'كتاب النكاح'),
    (20426, 'كتاب الطلاق'),
    (22281, 'كتاب الرضاعة'),
    (22564, 'كتاب البيوع'),
    (25291, 'كتاب الأقضية'),
    (27321, 'كتاب الشفعة'),
    (27538, 'كتاب المساقاة'),
    (27955, 'كتاب القراض'),
    (28654, 'كتاب العقول'),
    (29607, 'كتاب القسامة'),
    (29911, 'كتاب الرجم والحدود'),
    (30246, 'كتاب السرقة'),
    (30640, 'كتاب الأشربة'),
    (30808, 'كتاب الجامع'),
]

RUN_HEADERS = {'كتاب الموطأ', 'كِتَابُ الموطأ', 'كِتَابُ المُوطَأ', 'الإمام مالك بن أنس',
               'الإمام مالك', 'المُوطَأ', 'الموطأ', 'كِتَابُ الموهأ', 'كِتَابُ المُوطَّأ'}


def is_run_header(s):
    t = s.replace('**', '').strip()
    t = re.sub(r'\s+', ' ', t)
    return t in RUN_HEADERS or (len(t) < 40 and ('الموطأ' in t or 'المُوطَأ' in t) and 'كتاب' in t)


def is_separator(s):
    if s in ('---', '***', '___'):
        return True
    if len(s) >= 3 and set(s) <= set('-—_=*·.'):
        return True
    return False


PAGE_NOISE = re.compile(r'^[0-9٠-٩]{1,4}$')
PAGE_MIXED = re.compile(r'^[0-9٠-٩]{1,4}\s*\|\s*\S+')  # '142 | كِتَابُ الموطأ'
HADITH_START = re.compile(r'^(\d{1,4})\s*[-–]\s*(.*)$')
FOOTNOTE = re.compile(r'^\((\d+)\)\s*(.*)$')
FOOTNOTE_AR = re.compile(r'^\(([٠-٩]+)\)\s*(.*)$')
INLINE = re.compile(r'\((\d+)\)|\(([٠-٩]+)\)')

# ─── classification des notes : variante (vert) vs explicative (bleu) ─────
VARIANT_RE = re.compile(
    r'^(في\s*[\(\[(]|في الأصل|في الهامش|في هامش|بهامش|هكذا|كتب|كتبت|ضبط|ضبطت|'
    r'رسم|رسمت|سقط|سقطت|لم\s|زيد|زاد|زيادة|ألحق|ألحقت|وفي\s|ليس\s|ثبت|ثبتت|'
    r'حرف|ترسم|تكرر|وقع|ورد|بزيادة|بحذف|بدون|بفتح|بضم|بكسر|بسكون|بالتخفيف|بالتشديد|'
    r'ما بين معقوفين|في آخر|عند الأعظمي|عند عبد الباقي|عند بشار)')


def classify(note_text):
    return 'variant' if VARIANT_RE.match(note_text) else 'explanatory'


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


# ─── parse ────────────────────────────────────────────────────────────────
def parse():
    lines = SRC.read_text(encoding='utf-8').splitlines()
    if lines and lines[0].startswith('\ufeff'):
        lines[0] = lines[0][1:]

    book_by_line = {}
    for start_, title in BOOKS:
        book_by_line[start_ - 1] = title
    book_starts = sorted(book_by_line.keys())

    def book_of(i):
        b = ''
        for s in book_starts:
            if i >= s:
                b = book_by_line[s]
            else:
                break
        return b

    hadiths = []
    markers = []
    in_foot = False
    cur_note = None

    def ar2int(s):
        return int(s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')))

    def push_note(n, text):
        owner = None
        for (mn, mi) in markers:
            if mn == n:
                owner = mi
        if owner is None and hadiths:
            owner = len(hadiths) - 1
        if owner is not None and text:
            d = {'n': n, 'text': text, 'type': classify(text)}
            hadiths[owner]['notes'].append(d)
            return d
        return None

    def reset_foot():
        nonlocal in_foot, cur_note
        in_foot = False
        cur_note = None

    def reset_page():
        nonlocal in_foot, cur_note, markers
        in_foot = False
        cur_note = None
        markers = []

    for i, raw in enumerate(lines):
        s = raw.strip()
        if not s:
            continue
        if is_run_header(s):
            reset_page()
            continue
        if PAGE_MIXED.match(s) or PAGE_NOISE.match(s):
            reset_page()
            continue
        if is_separator(s):
            reset_foot()
            continue

        fm = FOOTNOTE.match(s) or FOOTNOTE_AR.match(s)
        if fm:
            n = ar2int(fm.group(1))
            text = fm.group(2).strip()
            cur_note = push_note(n, text)
            in_foot = True
            continue

        hm = HADITH_START.match(s)
        if hm and re.match(r'^(مَالِك|مالك|قَالَ|قال|حَدَّث|حدث|عَنْ|عن|أَنَّ|أن|مَالِكِ)', hm.group(2)):
            num = ar2int(hm.group(1))
            book = book_of(i)
            d = {'num': num, 'book': book, 'lines': [], 'notes': []}
            hadiths.append(d)
            reset_foot()
            body = hm.group(2)
            d['lines'].append(body)
            for m in INLINE.finditer(body):
                markers.append((ar2int(m.group(0)[1:-1]), len(hadiths) - 1))
            continue

        if s.startswith('#'):
            reset_foot()
            continue

        if in_foot and cur_note is not None and re.search(r'[\u0621-\u064a]', s):
            cur_note['text'] = (cur_note['text'] + ' ' + s).strip()
            continue

        if hadiths and not in_foot and re.search(r'[\u0621-\u064a]', s):
            hadiths[-1]['lines'].append(s)
            for m in INLINE.finditer(s):
                markers.append((ar2int(m.group(0)[1:-1]), len(hadiths) - 1))
            continue

    return hadiths



def clean_hadith_text(h):
    text = ' '.join(h['lines'])
    text = re.sub(r'\(\d+\)', '', text)
    text = re.sub(r'\([٠-٩]+\)', '', text)
    text = text.replace('<sup>', '').replace('</sup>', '')
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52;
        --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; --blue:#1e40af; }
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
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.7; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap;
        padding:.6rem .8rem; margin-bottom:1.2rem; border:1px solid var(--border); border-radius:10px;
        background:var(--card); position:sticky; top:0; z-index:10; }
      .vnav a { font-family:inherit; font-size:.95rem; padding:.3rem .9rem; text-decoration:none;
        background:var(--green); color:#fff; border-radius:8px; }
      .vnav a:hover { background:var(--green-dark); }
      .vnav a.disabled { background:#c9c0a8; pointer-events:none; }
      .hadith { margin:1rem 0; padding:1.1rem 1.2rem; background:#f4eedd; border:1px solid var(--border);
        border-radius:10px; text-align:justify; font-size:1.15rem; line-height:2.1; }
      .notes-title { margin:1.6rem 0 .6rem; font-size:1.05rem; font-weight:600; color:var(--gold);
        display:flex; align-items:center; gap:.6rem; }
      .notes-title::after { content:''; flex:1; height:1px; background:var(--border); }
      .note { margin:.5rem 0; font-size:1rem; text-align:justify; padding:.3rem .5rem; border-radius:6px; }
      .note .n { font-weight:700; margin-inline-end:.3rem; }
      .note.variant { color:var(--green-dark); border-inline-start:3px solid var(--green); }
      .note.explanatory { color:var(--blue); border-inline-start:3px solid var(--blue); }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .topics { display:grid; gap:.7rem; }
      .card { display:flex; align-items:center; gap:.8rem; padding:.8rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; min-width:2.2rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; padding:0 .4rem; }
      .card .label { font-size:1rem; font-weight:600; }
      .notice { margin:0 0 1.4rem; padding:.8rem 1rem; background:#fff8e6; border:1px solid #ecd9a0;
        border-radius:10px; font-size:.85rem; color:#8a6d1f; text-align:center; }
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


def book_slug(book):
    for idx, (_s, t) in enumerate(BOOKS, 1):
        if t == book:
            return f'book-{idx}'
    return 'book-0'


def lesson_page(h, prev_num, nxt_num):
    slug = book_slug(h['book'])
    phtml = f'<a href="{prev_num}.html">← السابق</a>' if prev_num else '<a class="disabled">← السابق</a>'
    nhtml = f'<a href="{nxt_num}.html">التالي →</a>' if nxt_num else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="/muwatta/">↑ الموطأ</a>'
           f'<a href="/muwatta/{slug}/">↑ {H.escape(h["book"])}</a>')
    text = clean_hadith_text(h)
    hadith_html = f'<div class="hadith">{H.escape(text)}</div>'
    notes_html = ''
    if h['notes']:
        items = '\n'.join(
            f'<div class="note {n["type"]}"><span class="n">({ar(n["n"])})</span>{H.escape(n["text"])}</div>'
            for n in h['notes'])
        notes_html = f'<div class="notes-title">الحواشي والتعليق</div>\n{items}'
    vnav = (f'      <div class="vnav">\n        {phtml}\n'
            f'        <a href="/muwatta/{slug}/">↑ {H.escape(h["book"])}</a>\n'
            f'        {nhtml}\n      </div>')
    body = '      <article>\n' + hadith_html + '\n' + notes_html + '\n      </article>'
    sub_html = f'{H.escape(h["book"])} — {H.escape(AUTHOR)}'
    return _shell(f'حديث {ar(h["num"])}', sub_html, nav, vnav + '\n' + body)


def book_index_page(book, items):
    slug = book_slug(book)
    cards = '\n'.join(
        f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
        f'<span class="label">حديث {ar(x["num"])}</span></a>'
        for x in items)
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="/muwatta/">↑ الموطأ</a>')
    body = f'      <div class="topics">\n{cards}\n      </div>'
    return _shell(book, f'{ar(len(items))} حديثًا', nav, body)


def main_index_page(books_counts):
    cards = '\n'.join(
        f'<a class="card" href="{book_slug(b)}/"><span class="dot">{ar(i)}</span>'
        f'<span class="label">{H.escape(b)}</span></a>'
        for i, (b, c) in enumerate(books_counts, 1))
    nav = f'<a href="/">→ الرئيسية</a>'
    notice = ''
    body = notice + f'      <div class="topics">\n{cards}\n      </div>'
    return _shell('الموطأ', f'{H.escape(AUTHOR)} — {ar(len(books_counts))} كتابًا', nav, body)


if __name__ == '__main__':
    import sys
    import glob as _glob
    hadiths = parse()
    if '--dry-run' in sys.argv:
        n_notes = sum(len(h['notes']) for h in hadiths)
        n_var = sum(1 for h in hadiths for n in h['notes'] if n['type'] == 'variant')
        n_exp = sum(1 for h in hadiths for n in h['notes'] if n['type'] == 'explanatory')
        print(f'{len(hadiths)} hadiths | notes {n_notes} (variantes {n_var}, explicatives {n_exp})')
        from collections import Counter
        bc = Counter(h['book'] for h in hadiths)
        print(f'{len(bc)} livres')
        for b, c in bc.items():
            print(f'  {b}: {c}')
        sys.exit(0)

    for f in _glob.glob(str(OUT / '**' / '[0-9]*.html'), recursive=True):
        Path(f).unlink()

    books = {}
    for h in hadiths:
        books.setdefault(h['book'], []).append(h)
    for b in books.values():
        b.sort(key=lambda x: x['num'])

    for book_title, items in books.items():
        slug = book_slug(book_title)
        (OUT / slug).mkdir(parents=True, exist_ok=True)
        for idx, h in enumerate(items):
            prev = items[idx - 1]['num'] if idx > 0 else None
            nxt = items[idx + 1]['num'] if idx < len(items) - 1 else None
            (OUT / slug / f'{h["num"]}.html').write_text(lesson_page(h, prev, nxt), encoding='utf-8')
        (OUT / slug / 'index.html').write_text(book_index_page(book_title, items), encoding='utf-8')

    book_order = []
    for _s, t in BOOKS:
        if t in books:
            book_order.append((t, len(books[t])))
    (OUT / 'index.html').write_text(main_index_page(book_order), encoding='utf-8')
    print(f'{len(hadiths)} hadiths écrits dans {OUT} ({len(books)} livres)')
