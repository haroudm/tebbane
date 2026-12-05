#!/usr/bin/env python3
"""Génère les leçons de « التَّفَائِسُ فِي أُنْسِ المَجَالِسِ » (جزءان) :
une leçon par درس + une leçon par section thématique (فوائد ومسائل).
Tachkeel conservé. Pages non liées (validation)."""
import re
import html as H
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SOURCES = [
    (Path('/media/malek/DONNEES/pydev/ocr/data_out/أنس المجالس ج1 (1)_ocr_gemini.md'), 'الجزء الأول'),
    (Path('/media/malek/DONNEES/pydev/ocr/data_out/أنس المجالس - الجزء الثاني_ocr_gemini.md'), 'الجزء الثاني'),
]
OUT = ROOT / 'uns-al-majalis'
OUT.mkdir(parents=True, exist_ok=True)

BOOK_TITLE = 'أنس المجالس'
AUTHOR = 'عبد الرزاق بن محمد الشريف'

DIAC = str.maketrans({c: None for c in 'ًٌٍَُِّْٰ'})

ORD = {
    'الأول': 1, 'الثاني': 2, 'الثالث': 3, 'الرابع': 4, 'الخامس': 5,
    'السادس': 6, 'السابع': 7, 'الثامن': 8, 'التاسع': 9, 'العاشر': 10,
    'الحادي عشر': 11, 'الثاني عشر': 12, 'الثالث عشر': 13, 'الرابع عشر': 14,
    'الخامس عشر': 15, 'السادس عشر': 16, 'السابع عشر': 17, 'الثامن عشر': 18,
    'التاسع عشر': 19, 'العشرون': 20, 'الحادي والعشرون': 21, 'الثاني والعشرون': 22,
    'الثالث والعشرون': 23, 'الرابع والعشرون': 24, 'الخامس والعشرون': 25,
    'السادس والعشرون': 26, 'السابع والعشرون': 27, 'الثامن والعشرون': 28,
    'التاسع والعشرون': 29, 'الثلاثون': 30,
}
ORD_WORDS = sorted(ORD.keys(), key=len, reverse=True)


def strip(s):
    return s.translate(DIAC)


def norm(s):
    s = strip(s)
    for a, b in [('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')]:
        s = s.replace(a, b)
    return s


def match_ordinal(text):
    t = norm(text).strip()
    for w in ORD_WORDS:
        if t.startswith(norm(w)):
            rest = t[len(norm(w)):]
            if not rest or rest[0] in ' :،؛|.':
                return ORD[w]
    return None


def detect_dars(s):
    """Détecte un en-tête de درس. Renvoie le numéro ou None."""
    t = norm(s).strip()
    m = re.match(r'^(?:#+\s*)?(?:\d+\s*\|\s*)?الدرس\s+(.+)$', t)
    if not m:
        return None
    return match_ordinal(m.group(1))


def strip_title(t):
    """Titre sans tachkeel (les titres ne portent pas de tachkeel)."""
    return strip(t).strip()


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def is_noise_line(s):
    t = s.strip()
    if not t:
        return True
    if t in ('---', '---|---|---', '---|---'):
        return True
    if set(t) <= set('_*·•'):  # artefacts de mise en forme
        return True
    # en-tête courant : 'N | titre' ou page seule
    if re.match(r'^\d+\s*\|\s*.+$', t):
        return True
    if re.match(r'^\d{1,3}$', t):
        return True
    # titre courant du livre
    tt = norm(t)
    if tt in ('التفائس في انس المجالس', 'انس المجالس', 'التفائس في انس المجالس المقدمه'):
        return True
    if len(tt) < 50 and ('انس المجالس' in tt or 'التفائس' in tt) and re.match(r'^\d+\s*\|', t):
        return True
    return False


def parse_part(src, part_label):
    lines = src.read_text(encoding='utf-8').splitlines()
    # fin du corps (فهرس / تصويبات)
    body_end = len(lines)
    for i, ln in enumerate(lines):
        s = ln.strip()
        if re.search(r'فهارس المدونة|الفهرست العام|مُلْحَق|تصويبات في الجزء', s) and i > 500:
            body_end = i
            break

    # 1. repérer les débuts de درس (première occurrence de chaque numéro)
    dars_starts = {}   # num -> (line, raw_heading)
    thematic_starts = []  # (line, title, level)
    for i in range(body_end):
        s = lines[i].strip()
        num = detect_dars(s)
        if num:
            if num not in dars_starts:
                dars_starts[num] = i
            continue
        # en-tête markdown thématique (hors درس)
        m = re.match(r'^(#{1,3})\s+(.+)$', s)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()
            # écarter les artefacts
            t = norm(title)
            if re.match(r'^[-–0-9]+$', t):
                continue
            if t == 'المقدمه' or t.startswith('المقدمه'):
                continue
            thematic_starts.append((i, title, level))

    # 2. frontière : début des sections thématiques (après le dernier درس)
    dars_line_max = max(dars_starts.values()) if dars_starts else -1
    thematic_after_dars = [x for x in thematic_starts if x[0] > dars_line_max]

    sections = []

    # المقدمة : tout ce qui précède le premier درس
    first_dars_line = min(dars_starts.values()) if dars_starts else body_end
    sections.append({
        'type': 'intro', 'label': f'المقدمة — {part_label}',
        'title': f'المقدمة — {part_label}',
        'body': lines[:first_dars_line],
    })

    # الدروس (ordre croissant des numéros)
    dars_nums = sorted(dars_starts)
    thematic_start_line = thematic_after_dars[0][0] if thematic_after_dars else body_end
    for idx, num in enumerate(dars_nums):
        start = dars_starts[num]
        end = dars_starts[dars_nums[idx + 1]] if idx + 1 < len(dars_nums) else thematic_start_line
        raw = lines[start].strip()
        # extraire le titre après l'ordinal
        after = re.sub(r'^(?:#+\s*)?(?:\d+\s*\|\s*)?الدرس\s+', '', norm(raw))
        title_tail = ''
        for w in ORD_WORDS:
            if after.startswith(norm(w)):
                title_tail = after[len(norm(w)):].lstrip(': :')
                break
        label = f'الدرس {arabic_ordinal(num)}'
        if title_tail:
            label += f': {title_tail}'
        sections.append({
            'type': 'dars', 'num': num, 'label': label, 'title': label,
            'part': part_label, 'body': lines[start:end],
        })

    # sections thématiques (ignorer les titres « parents » vides)
    for idx, (li, title, level) in enumerate(thematic_after_dars):
        end = thematic_after_dars[idx + 1][0] if idx + 1 < len(thematic_after_dars) else body_end
        body_lines = lines[li:end]
        # nombre de lignes de contenu (hors bruit et en-têtes)
        content_count = sum(1 for bl in body_lines
                            if bl.strip() and not is_noise_line(bl.strip())
                            and not re.match(r'^#{1,3}\s+', bl.strip()))
        if content_count < 2:
            continue  # titre « parent » sans contenu propre
        clean_t = strip_title(title)
        sections.append({
            'type': 'theme', 'title': clean_t, 'label': clean_t,
            'part': part_label, 'body': body_lines,
        })

    return sections


def arabic_ordinal(n):
    words = {v: k for k, v in ORD.items()}
    return words.get(n, str(n))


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
      article { font-size:1.1rem; text-align:justify; }
      article p { margin:.55rem 0; }
      article h3 { color:var(--green-dark); margin:1.2rem 0 .4rem; font-size:1.1rem; }
      .notes { margin-top:1.8rem; padding:1rem 1.2rem; background:#eef6ef;
        border:1px solid #bcd9c6; border-radius:10px; }
      .notes-title { font-weight:700; color:#14532d; margin-bottom:.5rem; }
      .note-ref { font-weight:600; color:#14532d; margin-top:.6rem; }
      .note-entry { color:#1a5c3a; font-size:.92rem; margin:.25rem 0; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .topics { display:grid; gap:.7rem; }
      .card { display:flex; align-items:center; gap:.8rem; padding:.8rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; min-width:2.2rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; padding:0 .4rem; }
      .card .label { font-size:1rem; font-weight:600; }
      .card .sub { display:block; font-size:.78rem; font-weight:400; color:#7a6f58; }
"""


def render_body(body_lines):
    """Rend le corps d'une leçon : paragraphes, titres h3, et notes de bas de
    page en vert foncé. Recolle les phrases coupées en bas de page."""
    SENT_END = ('.', '۔', '؟', '!', '»', ')', 'ـ')
    UNDER = re.compile(r'^_+\s*$')
    FOOT = re.compile(r'^\([٠-٩0-9]+\)\s*')

    content = []       # lignes de contenu ; '' = séparateur ; '\x01'+titre = h3
    footnotes = []     # {'ref': str|None, 'entries': [str]}
    cur_foot = None
    in_foot = False
    last_was_break = True

    for raw in body_lines:
        s = raw.strip()
        if not s:
            continue
        if UNDER.match(s):
            in_foot = True
            cur_foot = {'ref': None, 'entries': []}
            footnotes.append(cur_foot)
            last_was_break = True
            continue
        if is_noise_line(s) or detect_dars(s):
            in_foot = False
            last_was_break = True
            continue
        m = re.match(r'^(#{1,3})\s+(.+)$', s)
        if m:
            in_foot = False
            last_was_break = True
            title = m.group(2).strip()
            if re.match(r'^[-–0-9]+$', norm(title)):
                continue
            content.append('\x01' + title)
            continue
        if in_foot:
            if FOOT.match(s):
                cur_foot['entries'].append(s)
            elif cur_foot['ref'] is None:
                cur_foot['ref'] = s
            else:
                cur_foot['ref'] = cur_foot['ref'] + ' ' + s
            continue
        # ligne de contenu
        if FOOT.match(s):
            continue  # note isolée hors bloc (rare)
        if last_was_break and content and content[-1] \
                and not content[-1].startswith('\x01') \
                and not content[-1].rstrip().endswith(SENT_END):
            content[-1] = content[-1].rstrip() + ' ' + s
        else:
            content.append(s)
        last_was_break = False

    # rendu du contenu (paragraphes coupés aux changements de sujet)
    TOPIC = ('قال ', 'وقال ', 'فقال ', 'اما ', 'فاما ', 'واما ', 'ثم ', 'وليعل', 'فليعل',
             'فتلخص', 'وتلخص', 'ومما', 'فمما', 'الحمد', 'والحمد', 'الله ')
    html = []
    buf = []

    def flush():
        if buf:
            html.append('<p>' + ' '.join(H.escape(x) for x in buf) + '</p>')
            buf.clear()

    for c in content:
        if c == '':
            flush()
        elif c.startswith('\x01'):
            flush()
            html.append('<h3>' + H.escape(c[1:]) + '</h3>')
        else:
            t = norm(c).strip()
            if buf and any(t.startswith(m) for m in TOPIC):
                flush()
            buf.append(c)
    flush()

    # notes de bas de page en vert foncé
    non_empty_foot = [fn for fn in footnotes if fn['entries'] or fn['ref']]
    if non_empty_foot:
        parts = ['<div class="notes"><div class="notes-title">الحواشي</div>']
        for fn in non_empty_foot:
            if fn['ref']:
                parts.append('<div class="note-ref">' + H.escape(fn['ref']) + '</div>')
            for e in fn['entries']:
                parts.append('<div class="note-entry">' + H.escape(e) + '</div>')
        parts.append('</div>')
        html.append('\n'.join(parts))

    return '\n'.join(html)


def shell(title, sub, body, nav_html, up_href):
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(title)} — {H.escape(BOOK_TITLE)}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}
    </style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">{nav_html}</nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(title)}</h1>
        <p class="sub">{sub}</p>
      </header>
      {body}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def build():
    all_sections = []
    for src, part_label in SOURCES:
        all_sections.extend(parse_part(src, part_label))

    # pages
    for f in OUT.glob('[0-9]*.html'):
        f.unlink()

    for i, sec in enumerate(all_sections, 1):
        prev = i - 1 if i > 1 else None
        nxt = i + 1 if i < len(all_sections) else None
        phtml = f'<a href="{prev}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
        nhtml = f'<a href="{nxt}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
        nav = (f'<a href="/">→ الرئيسية</a>'
               f'<a href="/uns-al-majalis/">↑ {H.escape(BOOK_TITLE)}</a>')
        vnav = f'<div class="vnav">{phtml}<a href="/uns-al-majalis/">↑ {H.escape(BOOK_TITLE)}</a>{nhtml}</div>'
        sub = H.escape(sec.get('part', ''))
        body = f'<article>\n{render_body(sec["body"])}\n</article>'
        (OUT / f'{i}.html').write_text(
            shell(sec['title'], sub, vnav + body, nav, '/uns-al-majalis/'),
            encoding='utf-8')

    # index
    cards = '\n'.join(
        f'<a class="card" href="{i}.html"><span class="dot">{ar(i)}</span>'
        f'<span class="label">{H.escape(sec["label"])}<span class="sub">{H.escape(sec.get("part",""))}</span></span></a>'
        for i, sec in enumerate(all_sections, 1))
    idx_body = f'<div class="topics">\n{cards}\n</div>'
    nav = '<a href="/">→ الرئيسية</a>'
    (OUT / 'index.html').write_text(
        shell(BOOK_TITLE, f'{H.escape(AUTHOR)} — {ar(len(all_sections))} درسًا', idx_body, nav, '/'),
        encoding='utf-8')

    print(f'{len(all_sections)} leçons écrites dans {OUT}')


if __name__ == '__main__':
    build()
