#!/usr/bin/env python3
"""Génère « الأدب المفرد » (البخاري) — une leçon par باب. Matn = isnad + hadith,
notes de bas de page conservées. Non lié (validation)."""
import re
import html as H
import sys
import glob as _glob
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC = [p for p in Path('/media/malek/DONNEES/pydev/ocr/data_out').iterdir()
       if 'مفرد' in p.name][0]
OUT = ROOT / 'adab'
OUT.mkdir(parents=True, exist_ok=True)

BOOK_TITLE = 'الأدب المفرد'
AUTHOR = 'الإمام محمد بن إسماعيل البخاري'

DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIAC.sub('', s)


def is_run_header(s):
    t = s.replace('**', '').strip()
    t = strip_tashkeel(t)
    return (t == 'الادب المفرد' or t == 'الأدب المفرد' or
            (len(t) < 40 and ('الادب المفرد' in t or 'الأدب المفرد' in t)))


PAGE = re.compile(r'^[0-9٠-٩۰-۹]{1,3}$')
FOOTNOTE = re.compile(r'^\(([0-9٠-٩۰-۹]{1,3})\)\s*(.*)$')
CHAPTER = re.compile(r'^#*\s*([0-9٠-٩۰-۹ه]{1,4})\s*(?:\([0-9٠-٩۰-۹]{1,3}\)\s*)?[-–]\s*باب\s*(.*)$')
HADITH = re.compile(r'^([0-9٠-٩۰-۹]{1,4})\s*[-–]\s*(ثنا|ثَنَا|نَا|حدثنا|حَدَّثَنَا|أخبرنا)\b')


def d2int(s):
    if s.strip() == 'ه':  # OCR : ٥ lu comme ه
        return 5
    t = s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789'))
    return int(t) if t.isdigit() else 0


def clean_title(t):
    t = t.strip().rstrip(':،. ')
    t = re.sub(r'\(\s*[0-9٠-٩۰-۹]{1,3}\s*\)', '', t)  # marqueurs de note (N)
    t = t.strip()
    return t


def parse_fihris(lines):
    """Extrait les titres de باب depuis le فهرس الموضوعات (source plus fiable que
    les titres courants, souvent tronqués ou fautifs dans l'OCR)."""
    fstart = next((i for i, ln in enumerate(lines) if 'فهرس الموضوعات' in ln), None)
    if fstart is None:
        return {}
    fwd = re.compile(r'^[|#\s]*([0-9٠-٩۰-۹]{1,4})\s*(?:\([0-9٠-٩۰-۹]{1,3}\)\s*)?[-–]\s*باب\s*(.*)$')
    rev = re.compile(r'^[|\s]*[0-9٠-٩۰-۹]{1,4}\s*\|\s*([0-9٠-٩۰-۹]{1,4})\s*[-–]\s*باب\s*(.*)$')
    lookup = {}
    for ln in lines[fstart:]:
        s = strip_tashkeel(ln.strip())
        m = fwd.match(s) or rev.match(s)
        if not m:
            continue
        n = d2int(m.group(1))
        t = m.group(2).split('|')[0].strip()
        t = re.sub(r'\(\s*[0-9٠-٩۰-۹]{1,3}\s*\)', '', t).rstrip(':،. ').strip()
        if n and t and n not in lookup:
            lookup[n] = t
    return lookup


INLINE = re.compile(r'\(([0-9٠-٩۰-۹]{1,3})\)')


def parse():
    lines = SRC.read_text(encoding='utf-8').splitlines()

    # 1. positions des chapitres (corps du livre : on s'arrête au فهرس où les numéros recommencent)
    chap_pos = []
    line2chap = {}  # ligne du titre de chapitre -> index du chapitre
    prev_num = 0
    for i, ln in enumerate(lines):
        s = strip_tashkeel(ln.strip())
        m = CHAPTER.match(s)
        if m:
            num = d2int(m.group(1))
            if num < prev_num:
                break  # annexe / فهرس : les numéros de باب recommencent
            chap_pos.append((i, num, clean_title(m.group(2))))
            line2chap[i] = len(chap_pos) - 1
            prev_num = num

    # 2. parse global (hadiths + notes) avec ligne de départ, pour gérer les
    #    notes qui se poursuivent d'une page (et d'un chapitre) à l'autre.
    hadiths = []   # {'num','text','line'}
    notes = []     # {'n','text','line'}
    markers = []   # (note_num, hadith_idx) pour rattacher la note au hadith
    chap_markers = []  # (note_num, chapitre_idx) : notes de titre de chapitre
    in_foot = False
    cur_note = None

    def push_note(n, text, j):
        owner = None
        chap_owner = None
        for (mn, ci) in chap_markers:
            if mn == n:
                chap_owner = ci
                break
        if chap_owner is None:
            for (mn, mi) in markers:
                if mn == n:
                    owner = mi
                    break
        if owner is None and chap_owner is None and hadiths:
            owner = len(hadiths) - 1
        d = {'n': n, 'text': text, 'line': j, 'owner': owner, 'chap_owner': chap_owner}
        notes.append(d)
        return d

    for j, raw in enumerate(lines):
        s = raw.strip()
        if not s:
            continue
        if is_run_header(s) or PAGE.match(s):
            in_foot = False
            cur_note = None
            markers.clear()  # la numérotation des notes recommence à chaque page
            chap_markers.clear()
            continue
        if s in ('---', '---|---|---'):
            in_foot = False
            cur_note = None
            continue
        # titre de chapitre : ne pas le mêler au texte du hadith précédent
        cm = CHAPTER.match(strip_tashkeel(s))
        if cm:
            in_foot = False
            cur_note = None
            if j in line2chap:
                for mm in INLINE.finditer(cm.group(2)):
                    chap_markers.append((d2int(mm.group(1)), line2chap[j]))
            continue
        # suite inter-page d'une note (ligne commençant par '=')
        if s.startswith('=') and not s.startswith('=='):
            body = s.lstrip('= ').strip()
            if notes and re.search(r'[\u0621-\u064a]', body):
                notes[-1]['text'] = (notes[-1]['text'] + ' ' + body).strip()
            continue
        hm = HADITH.match(strip_tashkeel(s.replace('*', '')))
        if hm:
            hnum = d2int(hm.group(1))
            body = re.sub(r'^\*{0,2}\s*[0-9٠-٩۰-۹]{1,4}\s*[-–]\s*\*{0,2}\s*', '', s)
            hadiths.append({'num': hnum, 'text': body, 'line': j})
            in_foot = False
            cur_note = None
            for m in INLINE.finditer(body):
                markers.append((d2int(m.group(1)), len(hadiths) - 1))
            continue
        fm = FOOTNOTE.match(s)
        if fm:
            n = d2int(fm.group(1))
            text = fm.group(2).strip()
            cur_note = push_note(n, text, j)
            in_foot = True
            continue
        # ligne de continuation
        if in_foot and cur_note is not None and re.search(r'[\u0621-\u064a]', s):
            cur_note['text'] = (cur_note['text'] + ' ' + s).strip()
            continue
        if hadiths and not in_foot and re.search(r'[\u0621-\u064a]', s):
            hadiths[-1]['text'] = (hadiths[-1]['text'] + ' ' + s).strip()
            for m in INLINE.finditer(s):
                markers.append((d2int(m.group(1)), len(hadiths) - 1))
            continue

    # 3. nettoyage : retirer les marqueurs (N) du matn et les '=' restants
    for h in hadiths:
        h['text'] = re.sub(r'\(\s*[0-9٠-٩۰-۹]{1,3}\s*\)', '', h['text'])
        h['text'] = re.sub(r'\s+', ' ', h['text']).strip()
    for n in notes:
        n['text'] = n['text'].rstrip('= ').strip()
        n['text'] = re.sub(r'\s+', ' ', n['text']).strip()

    # 4. rattacher hadiths et notes aux chapitres
    fihris = parse_fihris(lines)

    def chapter_of(line_idx):
        if line_idx < chap_pos[0][0]:
            return -1  # avant le premier chapitre (introduction / éditeur)
        idx = 0
        for k, (li, _n, _t) in enumerate(chap_pos):
            if line_idx >= li:
                idx = k
            else:
                break
        return idx

    chapters = [{'num': n, 'title': fihris.get(n) or t, 'hadiths': [], 'notes': []}
                for (_li, n, t) in chap_pos]
    for h in hadiths:
        ci = chapter_of(h['line'])
        if ci >= 0:
            chapters[ci]['hadiths'].append(h)
    for n in notes:
        # rattacher la note au chapitre du hadith qu'elle annote (et non à sa
        # ligne physique, car les notes sont regroupées en bas de page)
        if n.get('chap_owner') is not None:
            ci = n['chap_owner']  # note de titre de chapitre
        elif n.get('owner') is not None and 0 <= n['owner'] < len(hadiths):
            ci = chapter_of(hadiths[n['owner']]['line'])
        else:
            ci = chapter_of(n['line'])
        if ci >= 0:
            chapters[ci]['notes'].append(n)

    return chapters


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
      .hadith { margin:1rem 0; padding:1rem 1.2rem; background:#f4eedd; border:1px solid var(--border);
        border-radius:10px; text-align:justify; }
      .hadith .n { color:var(--gold); font-weight:700; margin-inline-end:.4rem; }
      .notes { margin-top:.6rem; font-size:.88rem; color:#6b6250; border-top:1px dashed var(--border); padding-top:.4rem; }
      .notes div { margin:.3rem 0; }
      .notes .nn { color:var(--green); font-weight:700; }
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


def lesson_page(ch, idx, total, prev_num, nxt_num):
    phtml = f'<a href="{prev_num}.html">← السابق</a>' if prev_num else '<a class="disabled">← السابق</a>'
    nhtml = f'<a href="{nxt_num}.html">التالي →</a>' if nxt_num else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="/adab/">↑ {H.escape(BOOK_TITLE)}</a>')
    blocks = []
    owned = {i: [] for i in range(len(ch['hadiths']))}
    orphan_notes = []
    for n in ch['notes']:
        if n.get('owner') is not None and 0 <= n['owner'] < len(ch['hadiths']):
            owned[n['owner']].append(n)
        else:
            orphan_notes.append(n)
    for i, hd in enumerate(ch['hadiths']):
        h = f'<div class="hadith"><span class="n">({ar(hd["num"])})</span>{H.escape(hd["text"])}</div>'
        if owned[i]:
            h += '<div class="notes">' + '\n'.join(
                f'<div><span class="nn">({ar(n["n"])})</span> {H.escape(n["text"])}</div>'
                for n in owned[i]) + '</div>'
        blocks.append(h)
    if orphan_notes:
        blocks.append('<div class="notes">' + '\n'.join(
            f'<div><span class="nn">({ar(n["n"])})</span> {H.escape(n["text"])}</div>'
            for n in orphan_notes) + '</div>')
    vnav = (f'      <div class="vnav">\n        {phtml}\n'
            f'        <a href="/adab/">↑ {H.escape(BOOK_TITLE)}</a>\n'
            f'        {nhtml}\n      </div>')
    body = '      <article>\n' + '\n'.join(blocks) + '\n      </article>'
    title = ('باب ' + ch['title']) if ch['title'] else 'باب'
    return _shell(title, f'{H.escape(BOOK_TITLE)} — {H.escape(AUTHOR)}', nav, vnav + '\n' + body)


def index_page(chapters):
    cards = '\n'.join(
        f'<a class="card" href="{i}.html"><span class="dot">{ar(c["num"])}</span>'
        f'<span class="label">{"باب " + H.escape(c["title"]) if c["title"] else "باب"}</span></a>'
        for i, c in enumerate(chapters, 1))
    nav = f'<a href="/">→ الرئيسية</a>'
    body = f'      <div class="topics">\n{cards}\n      </div>'
    return _shell(BOOK_TITLE, f'{H.escape(AUTHOR)} — {ar(len(chapters))} بابًا', nav, body)


if __name__ == '__main__':
    chapters = parse()
    n_hadith = sum(len(c['hadiths']) for c in chapters)
    n_notes = sum(len(c['notes']) for c in chapters)
    if '--dry-run' in sys.argv:
        print(f'{len(chapters)} chapitres | {n_hadith} hadiths | {n_notes} notes')
        for c in chapters[:15]:
            print(f"  {c['num']:4d} | باب {c['title'][:40]} | {len(c['hadiths'])} hadiths")
        sys.exit(0)

    for f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(f).unlink()
    for i, c in enumerate(chapters):
        prev = i if i > 0 else None
        nxt = i + 2 if i + 1 < len(chapters) else None
        (OUT / f'{i+1}.html').write_text(lesson_page(c, i, len(chapters), prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page(chapters), encoding='utf-8')
    print(f'{len(chapters)} chapitres ({n_hadith} hadiths) écrits dans {OUT}')
