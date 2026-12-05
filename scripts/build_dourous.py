#!/usr/bin/env python3
"""Extrait les محاضرات de « نفائس المحاضرات » (sauf المحاضرة الخمسون)
et génère les pages HTML des leçons + la page catégorie « دروس ». """
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/نفائس المحاضرات_ocr_deepseek.md')
OUT = Path('/media/malek/DONNEES/pydev/tebbane/dourous')
OUT.mkdir(parents=True, exist_ok=True)

ORDINALS = {
    'الأولى': 1, 'الثانية': 2, 'الثالثة': 3, 'الرابعة': 4, 'الخامسة': 5,
    'السادسة': 6, 'السابعة': 7, 'الثامنة': 8, 'التاسعة': 9, 'العاشرة': 10,
    'الحادية عشرة': 11, 'الثانية عشرة': 12, 'الثالثة عشرة': 13, 'الرابعة عشرة': 14,
    'الخامسة عشرة': 15, 'السادسة عشرة': 16, 'السابعة عشرة': 17, 'الثامنة عشرة': 18,
    'التاسعة عشرة': 19, 'العشرون': 20, 'الحادية والعشرون': 21, 'الثانية والعشرون': 22,
    'الثالثة والعشرون': 23, 'الرابعة والعشرون': 24, 'الخامسة والعشرون': 25,
    'السادسة والعشرون': 26, 'السابعة والعشرون': 27, 'الثامنة والعشرون': 28,
    'التاسعة والعشرون': 29, 'الثلاثون': 30, 'الحادية والثلاثون': 31,
    'الثانية والثلاثون': 32, 'الثالثة والثلاثون': 33, 'الرابعة والثلاثون': 34,
    'الخامسة والثلاثون': 35, 'السادسة والثلاثون': 36, 'السابعة والثلاثون': 37,
    'الثامنة والثلاثون': 38, 'التاسعة والثلاثون': 39, 'الأربعون': 40,
    'الحادية والأربعون': 41, 'الثانية والأربعون': 42, 'الثالثة والأربعون': 43,
    'الرابعة والأربعون': 44, 'الخامسة والأربعون': 45, 'السادسة والأربعون': 46,
    'السابعة والأربعون': 47, 'الثامنة والأربعون': 48, 'التاسعة والأربعون': 49,
    'الخمسون': 50,
}

DIAC = str.maketrans({c: None for c in 'ًٌٍَُِّْٰ'})

def normalize(s: str) -> str:
    return s.translate(DIAC).replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')

def ordinal_to_int(ordinal: str):
    key = normalize(ordinal).strip()
    for k, v in ORDINALS.items():
        if normalize(k) == key:
            return v
    return None

def ar(n: int) -> str:
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


TITLE_CORRECTIONS = {
    'الناس ثلاثة': 'الناس ثلاثة ومع شرح الحديث لا تشد الرحال إلا إلى ثلاثة مساجد',
}


def clean_title(t: str) -> str:
    """Titre sans tachkeel + corrections manuelles."""
    t = t.translate(DIAC).strip()
    return TITLE_CORRECTIONS.get(t, t)

# ─── Lecture et découpe ────────────────────────────────────────────────────
lines = SRC.read_text(encoding='utf-8').splitlines()

# positions des en-têtes de محاضرة (heading #, gras **, ou texte simple)
lecture_starts = []
for i, ln in enumerate(lines):
    s = ln.strip()
    s = re.sub(r'<[^>]+>', '', s)  # retirer les balises HTML éventuelles
    s2 = s.lstrip('#*').strip().rstrip('*').strip()
    if len(s2) < 60:
        m = re.match(r'^المحاضرة\s+(.+)$', s2)
        if m:
            lecture_starts.append((i, m.group(1).strip()))

# la leçon 50 (سيرة الهرري) et la 51 (موافقة الهرري) sont exclues
lectures = []
for idx, (start, ordinal) in enumerate(lecture_starts):
    num = ordinal_to_int(ordinal)
    if num is None or num >= 50:
        continue
    end = lecture_starts[idx + 1][0] if idx + 1 < len(lecture_starts) else len(lines)
    lectures.append({'num': num, 'ordinal': ordinal, 'start': start, 'end': end, 'lines': lines[start:end]})

# ─── Nettoyage et extraction titre/corps ───────────────────────────────────
RUNNING = re.compile(r'^[*#]*\s*(?:نفائس|نقائض|نقائص|نقاش|تناقض)\s*المحاضرات\s*[*#]*$')
RUNNING_TEXT = re.compile(r'(?:نفائس|نقائض|نقائص|نقاش|تناقض)\s*المحاضرات')
PAGE = re.compile(r'^\s*[٠-٩0-9]{1,3}\s*$')
SEP = re.compile(r'^\s*-{3,}\s*$')
AST = re.compile(r'^\s*\*{2,}\s*$')
FOOT = re.compile(r'^\s*\([٠-٩0-9]+\)\s*')

def clean_and_split(body_lines):
    """Retourne (title_lines, body_clean)."""
    # titre = lignes entre le titre de la محاضرة et « بسم الله »
    title = []
    bism = None
    for i, ln in enumerate(body_lines[1:], start=1):  # sauter l'en-tête محاضرة
        n = normalize(re.sub(r'<[^>]+>', '', ln).strip())
        if n.startswith('بسم') or n.startswith('باسم'):
            bism = i
            break
        title.append(ln)
    if bism is None:
        bism = 1
    body = body_lines[bism:]

    # nettoyage du corps — gère les coupures de page (notes de bas de page qui
    # interrompent une phrase) en recollant la suite au texte précédent.
    SENT_END = ('۔', '.', '؟', '!')

    # Première passe : classer chaque ligne (contenu / blanc / note / bruit)
    tagged = []  # (kind, text) : kind ∈ content, blank, foot, noise
    in_foot = False
    for ln in body:
        raw = re.sub(r'<[^>]+>', '', ln).strip()
        if RUNNING.match(raw) or PAGE.match(raw):
            in_foot = False
            tagged.append(('noise', ''))
        elif SEP.match(raw) or AST.match(raw):
            tagged.append(('noise', ''))
        elif FOOT.match(raw):
            in_foot = True
            tagged.append(('foot', ''))
        elif not raw:
            tagged.append(('blank', ''))
        elif in_foot:
            tagged.append(('foot', ''))  # suite de note de bas de page
        else:
            ln2 = RUNNING_TEXT.sub('', ln)
            ln2 = re.sub(r'<br\s*/?>', ' ', ln2)
            ln2 = re.sub(r'<[^>]+>', '', ln2)
            tagged.append(('content', ln2.strip()))

    # Deuxième passe : construire la sortie (blancs conservés uniquement comme
    # vrais séparateurs de paragraphe ; notes et coupures de page supprimées).
    out = []
    join_next = False
    n = len(tagged)
    for i, (kind, text) in enumerate(tagged):
        if kind == 'noise':
            continue
        if kind == 'foot':
            if out and out[-1] != '' and not out[-1].rstrip().endswith(SENT_END):
                join_next = True
            continue
        if kind == 'blank':
            # blanc = séparateur authentique seulement si les deux lignes
            # utiles voisines sont du contenu (sinon c'est une coupure de page)
            p = i - 1
            while p >= 0 and tagged[p][0] == 'blank':
                p -= 1
            prev_kind = tagged[p][0] if p >= 0 else None
            j = i + 1
            while j < n and tagged[j][0] == 'blank':
                j += 1
            next_kind = tagged[j][0] if j < n else None
            if prev_kind == 'content' and next_kind == 'content' and out and out[-1] != '':
                out.append('')
            continue
        # contenu
        if join_next:
            out[-1] = out[-1].rstrip() + ' ' + text
            join_next = False
        else:
            out.append(text)
    return title, out

# ─── Conversion markdown → HTML (corps) ────────────────────────────────────
def inline(s: str) -> str:
    s = H.escape(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\((١|٢|٣|٤|٥|٦|٧|٨|٩|٠)\)', '', s)
    s = re.sub(r'\(\s*[٠-٩0-9]+\s*\)', '', s)
    return s

def body_to_html(clean_lines):
    blocks = []
    buf = []
    def flush():
        if buf:
            blocks.append('<p>' + ' '.join(buf) + '</p>')
            buf.clear()
    bullets = []
    def flush_bullets():
        if bullets:
            blocks.append('<ul>' + ''.join(f'<li>{x}</li>' for x in bullets) + '</ul>')
            bullets.clear()
    poem = []
    def flush_poem():
        if poem:
            blocks.append('<div class="poem">' + ''.join(f'<p>{x}</p>' for x in poem) + '</div>')
            poem.clear()
    for ln in clean_lines:
        s = ln.strip()
        if not s:
            flush_bullets(); flush(); flush_poem()
            continue
        if s.startswith('|'):
            # rangée de tableau (poème) : | a | b |
            flush(); flush_bullets()
            cells = [c.strip() for c in s.strip('|').split('|')]
            cells = [inline(c) for c in cells if c and not re.fullmatch(r'-{3,}', c)]
            if cells:
                poem.append('  •  '.join(cells))
            continue
        if s.startswith('- ') or s.startswith('•') or s.startswith('\\-') or s.startswith('◦'):
            flush(); flush_poem()
            txt = s
            for prefix in ('- ', '•', '\\-', '◦'):
                if txt.startswith(prefix):
                    txt = txt[len(prefix):].strip()
                    break
            if txt:
                bullets.append(inline(txt))
        elif s.startswith('#'):
            flush_bullets(); flush(); flush_poem()
            level = len(s) - len(s.lstrip('#'))
            txt = inline(s.lstrip('#').strip())
            tag = 'h3' if level >= 3 else 'h2'
            blocks.append(f'<{tag}>{txt}</{tag}>')
        else:
            flush_poem()
            if bullets:
                # suite d'une puce (l'indentation a été perdue par l'OCR)
                bullets[-1] = bullets[-1] + ' ' + inline(s)
            else:
                buf.append(inline(s))
    flush_bullets(); flush(); flush_poem()
    return '\n'.join(blocks)

def category_of(num):
    if num in (1, 2, 13, 21, 40, 49):
        return 'منهج العلم وعام'
    if 3 <= num <= 12 or 14 <= num <= 20 or num in (42, 47, 48):
        return 'التوحيد والعقيدة'
    if 22 <= num <= 28 or num in (41, 43, 44, 45):
        return 'الردود على الفرق'
    if 29 <= num <= 34:
        return 'التوسل والزيارة والتبرك'
    if 35 <= num <= 39 or num == 46:
        return 'الأنبياء والرسل'
    return 'عام'

# ─── Préparation des données ───────────────────────────────────────────────
data = []
for L in lectures:
    title_raw, body_clean = clean_and_split(L['lines'])
    # titre : nettoyer les marqueurs ## et **
    title_txt = []
    for t in title_raw:
        t = t.strip()
        t = re.sub(r'^#+\s*', '', t)
        t = re.sub(r'\*\*', '', t)
        t = t.strip()
        if t and not RUNNING.match(t) and not PAGE.match(t):
            title_txt.append(t)
    title = ' '.join(title_txt).strip()
    # troncature au basmala / hamd s'ils ont débordé dans le titre
    title = re.split(r'بسم الله|بِسْمِ الله|بِسْمِ اللَّه|الحمدُ لله|الحمد لله|الرَّحْمَنِ الرَّحِيم|الرَّحْمٰنِ الرَّحِيم', title)[0].strip()
    title = re.sub(r'<br\s*/?>', ' ', title)
    title = re.sub(r'<[^>]+>', '', title).strip()
    title = re.sub(r'\s+', ' ', title).strip()
    data.append({
        'num': L['num'],
        'ordinal': L['ordinal'],
        'title': title or 'محاضرة',
        'category': category_of(L['num']),
        'label': f'المحاضرة {L["ordinal"]}',
        'body_html': body_to_html(body_clean),
    })
    print(f'{L["num"]:3d} | {L["ordinal"]} | {title[:60]}')

# ─── Leçon bonus : خطبة كتاب براءة الأشعريين ────────────────────────────
BONUS_SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/tebbane1_ocr_deepseek.md')

# phrases percutantes à mettre en évidence
KEY_PHRASES = [
    'فجاءت بحمد الله حصناً منيعاً لا يرام',
    'ولا تفيد هذه الخلاصة مَنْ مرق الى الجهة الاخرى',
    'وتنحصر أمهات عقائد محمد بن عبد الوهاب ومقلديه في أربع',
    'ولا شك ان التكفير سِمَةَ الخوارج',
    'براءة الأشعريين من عقائد المخالفين',
    'إن يد الله على الجماعة',
]


def bonus_body():
    lines = BONUS_SRC.read_text(encoding='utf-8').splitlines()
    clean = []
    for ln in lines:
        s = ln.strip()
        if s in ('```markdown', '```'):
            continue
        if re.match(r'^[—–-]+\s*\d+\s*[—–-]+$', s):  # numéro de page
            continue
        if re.match(r'^#+\s*خطبة الكتاب\s*$', s):  # titre déjà dans le h1
            continue
        if s in ('بسم الله الرحمن الرحيم', '* * *', '***'):  # basmala + séparateur
            continue
        clean.append(s)  # garder les lignes vides pour séparer les paragraphes

    # regrouper en blocs (paragraphes + titres ##)
    blocks = []
    buf = []
    for s in clean:
        if not s:
            if buf:
                blocks.append(' '.join(buf))
                buf = []
        elif s.startswith('#'):
            if buf:
                blocks.append(' '.join(buf))
                buf = []
            blocks.append(s)
        else:
            buf.append(s)
    if buf:
        blocks.append(' '.join(buf))

    # fusionner les paragraphes coupés par un saut de page (fin sans ponctuation)
    merged = []
    for b in blocks:
        if (merged and not b.startswith('#') and not merged[-1].startswith('#')
                and not re.search(r'[٠.؟!،»]\s*$', merged[-1])):
            merged[-1] = merged[-1] + ' ' + b
        else:
            merged.append(b)
    blocks = merged

    def inline(txt):
        txt = H.escape(txt)
        txt = re.sub(r'«([^»]+)»', r'<span class="hadith">«\1»</span>', txt)
        for k in KEY_PHRASES:
            txt = txt.replace(k, f'<span class="key">{k}</span>')
        return txt

    out = []
    for b in blocks:
        if b.startswith('#'):
            out.append(f'<h2>{H.escape(b.lstrip("#").strip())}</h2>')
        else:
            out.append(f'<p>{inline(b)}</p>')
    out.append('<p class="note">المصدر: خطبة كتاب براءة الأشعريين</p>')
    return '\n'.join(out)

data.append({
    'num': 100,
    'ordinal': 'خطبة',
    'title': 'مفهوم الفرقة الناجية للشيخ العربي التبان',
    'category': 'منهج العلم وعام',
    'label': 'خطبة كتاب براءة الأشعريين',
    'body_html': bonus_body(),
})

# ─── Leçon bonus : الشيخ التبان يفضح المجسّمة ────────────────────────────
import build_radud

def radud_body():
    paras = '\n'.join(f'<p>{H.escape(p)}</p>' for p in build_radud.BODY)
    note = f'<p class="note">{H.escape(build_radud.FOOTNOTE)}</p>'
    return paras + '\n' + note

data.append({
    'num': 101,
    'ordinal': 'ردّ',
    'title': build_radud.TITLE,
    'category': build_radud.CATEGORY,
    'label': build_radud.LABEL,
    'body_html': radud_body(),
})

# tri par numéro
data.sort(key=lambda d: d['num'])
print(f'\nTotal leçons : {len(data)}')

# ─── Génération HTML ─────────────────────────────────────────────────────
CSS = """
      :root { --cream: #faf6ee; --card: #fff; --ink: #3a3528; --green: #1e6b52;
        --green-dark: #15533f; --gold: #b48a3f; --border: #e7dcc3; }
      * { box-sizing: border-box; }
      body { margin: 0; min-height: 100vh; background: radial-gradient(circle at 50% 0%, #f3ead5 0%, var(--cream) 46%);
        color: var(--ink); font-family: 'Noto Naskh Arabic','Amiri',serif; line-height: 2; }
      .frame { max-width: 780px; margin: 0 auto; padding: 2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; gap:.75rem; padding-bottom:.8rem;
        border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color: var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color: var(--gold); }
      header { text-align:center; margin-bottom:1.4rem; }
      .basmala { font-size:1.25rem; font-weight:600; color: var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.5rem,4vw,2rem); font-weight:700; color:var(--green-dark); line-height:1.5; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap;
        padding:.6rem .8rem; margin-bottom:1.2rem; border:1px solid var(--border); border-radius:10px;
        background:var(--card); position:sticky; top:0; z-index:10; }
      .vnav a, .vnav button { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none;
        background:var(--green); color:#fff; border:none; border-radius:8px; cursor:pointer; }
      .vnav a:hover, .vnav button:hover { background:var(--green-dark); }
      .vnav a.disabled { background:#c9c0a8; pointer-events:none; }
      .vnav select { font-family:inherit; font-size:1rem; padding:.3rem .5rem; border:1px solid #d8d2c4;
        border-radius:8px; background:#fff; max-width:11rem; }
      article { font-size:1.08rem; text-align:justify; }
      article h2 { color:var(--green-dark); font-size:1.3rem; margin:1.4rem 0 .5rem; }
      article h3 { color:var(--green-dark); font-size:1.15rem; margin:1.2rem 0 .4rem; }
      article p { margin:.5rem 0; }
      article .note { color:#57534e; font-size:0.95em; margin-top:1.4rem; }
      article .hadith { color:var(--green); font-weight:600; }
      article .key { color:var(--gold); font-weight:700; }
      article ul { margin:.5rem 0; padding-inline-start:1.4rem; }
      article li { margin:.3rem 0; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .topics { display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:.7rem; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold); display:flex; align-items:center; gap:.6rem; }
      .section-title::after { content:''; flex:1; height:1px; background:var(--border); }
      .card { display:flex; align-items:center; gap:.8rem; padding:.8rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; width:2rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.8rem; }
      .card .label { font-size:1rem; font-weight:600; }
      .card .sub { display:block; font-size:.8rem; font-weight:400; color:#7a6f58; }
      .poem { text-align:center; margin:1rem 0; }
      .poem p { margin:.45rem 0; line-height:2.2; }
"""

def lesson_page(d, prev, nxt, all_lessons):
    num, ordinal, title, label = d['num'], d['ordinal'], d['title'], d['label']
    opts = '\n'.join(
        f'<option value="{x["num"]}">{x["label"]}</option>' for x in all_lessons)
    prev_html = (f'<a href="{prev["num"]}">← السابقة</a>' if prev else '<a class="disabled">← السابقة</a>')
    next_html = (f'<a href="{nxt["num"]}">التالية →</a>' if nxt else '<a class="disabled">التالية →</a>')
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(title)} — موقع الشيخ العربي التبّان</title>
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
        <a href="./">↑ دروس</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:90px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(title)}</h1>
        <p class="sub">{label} · {d['category']}</p>
      </header>
      <div class="vnav">
        {prev_html}
        <select id="lessonSelect" onchange="if(this.value)location.href=this.value;">
          <option value="{num}" selected>{label}</option>
{opts}
        </select>
        {next_html}
      </div>
      <article>
{d['body_html']}
      </article>
      <div class="vnav" style="position:static;">
        {prev_html}
        <a href="./">↑ دروس</a>
        {next_html}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''

# ─── Sous-catégories liées au المولد النبوي (liens externes) ─────────────
MAWLID_DIR = OUT.parent / 'munasabat-islamiyya' / 'mawlid'
MAWLID_LINKS = [
    ('صفاته وشمائله وأخلاقه', range(46, 60)),   # 46..59
    ('محبته ومدحه وفضله', range(60, 74)),        # 60..73
]


def _mawlid_title(num):
    p = MAWLID_DIR / f'{num}.html'
    if not p.exists():
        return None
    html = p.read_text(encoding='utf-8')
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.DOTALL)
    if not m:
        return None
    return re.sub(r'<[^>]+>', '', m.group(1)).strip()


def mawlid_sections_html():
    parts = []
    for title, rng in MAWLID_LINKS:
        cards = []
        for num in rng:
            t = _mawlid_title(num)
            if not t:
                continue
            cards.append(f'<a class="card" href="/munasabat-islamiyya/mawlid/{num}"><span class="dot">{ar(num)}</span><span class="label">{H.escape(t)}</span></a>')
        if cards:
            parts.append(f'<div class="section-title">{title} ({len(cards)})</div>\n<div class="topics">\n' + '\n'.join(cards) + '\n</div>')
    return '\n'.join(parts)


def category_page(all_lessons):
    # grouper par sous-catégorie (dans l'ordre d'apparition)
    categories = []
    for x in all_lessons:
        if x['category'] not in categories:
            categories.append(x['category'])
    sections = []
    for cat in categories:
        items = [x for x in all_lessons if x['category'] == cat]
        cards = '\n'.join(
            f'<a class="card" href="{x["num"]}"><span class="dot">{ar(x["num"])}</span>'
            f'<span class="label">{H.escape(clean_title(x["title"]))}<span class="sub">{x["label"]}</span></span></a>'
            for x in items)
        sections.append(f'<div class="section-title">{cat} ({len(items)})</div>\n<div class="topics">\n{cards}\n</div>')
    # insérer les sous-catégories mawlid juste après « التوحيد والعقيدة »
    mawlid_html = mawlid_sections_html()
    inserted = False
    for _i, _sec in enumerate(sections):
        if _sec.startswith('<div class="section-title">التوحيد والعقيدة'):
            sections.insert(_i + 1, mawlid_html)
            inserted = True
            break
    if not inserted:
        sections.append(mawlid_html)
    # leçons externes à injecter dans les sections existantes
    EXTERNAL = {
        'التوحيد والعقيدة': [
            ('/sharh-bad-ibarat-al-tahawiyya', 'شرح بعض عبارات العقيده الطحاويه', 'الشيخ عبد الرزاق'),
        ],
    }
    for _i, _sec in enumerate(sections):
        for cat, cards in EXTERNAL.items():
            if _sec.startswith(f'<div class="section-title">{cat}'):
                _sec = re.sub(r'\((\d+)\)</div>',
                              lambda m: f'({int(m.group(1)) + len(cards)})</div>', _sec, count=1)
                extra = '\n'.join(
                    f'<a class="card" href="{href}"><span class="dot">◦</span>'
                    f'<span class="label">{H.escape(label)}<span class="sub">{H.escape(sub)}</span></span></a>'
                    for href, label, sub in cards)
                idx = _sec.rfind('</div>')
                _sec = _sec[:idx] + extra + '\n' + _sec[idx:]
                sections[_i] = _sec
    # leçon externe : مذهب السادة المالكية (souhnoun.com)
    sections.append(
        '<div class="section-title">مذهب السادة المالكية (1)</div>\n'
        '<div class="topics">\n'
        '<a class="card" href="/tark-al-amal-yawm-al-jumua"><span class="dot">١</span>'
        '<span class="label">تحرير مذهب السادة المالكية في ترك العمل يوم الجمعة</span></a>\n'
        '</div>')
    # leçons souhnoun : injectées dans les sections par thème (ou section nouvelle)
    import json as _json
    _souhnoun = _json.loads((Path(__file__).parent / 'souhnoun_sections.json').read_text(encoding='utf-8'))
    _by_section = {}
    for d in _souhnoun:
        _by_section.setdefault(d['section'], []).append(d)
    for _name, _lessons in _by_section.items():
        _cards = '\n'.join(
            f'<a class="card" href="/souhnoun/{d["num"]}"><span class="dot">{ar(d["num"])}</span>'
            f'<span class="label">{H.escape(clean_title(d["title"]))}</span></a>'
            for d in _lessons)
        _found = False
        for _i, _sec in enumerate(sections):
            if _sec.startswith(f'<div class="section-title">{_name}'):
                _sec = re.sub(r'\((\d+)\)</div>',
                              lambda m: f'({int(m.group(1)) + len(_lessons)})</div>', _sec, count=1)
                _idx = _sec.rfind('</div>')
                _sec = _sec[:_idx] + _cards + '\n' + _sec[_idx:]
                sections[_i] = _sec
                _found = True
                break
        if not _found:
            sections.append(f'<div class="section-title">{_name} ({len(_lessons)})</div>\n'
                            f'<div class="topics">\n{_cards}\n</div>')
    # renombrer les puces séquentiellement dans chaque section (uniformisation)
    def renumber_all(html):
        parts = re.split(r'(<div class="section-title">[^<]*</div>)', html)
        out = []
        counter = 0
        for part in parts:
            if part.startswith('<div class="section-title">'):
                out.append(part)
                counter = 0
            else:
                def repl(m):
                    nonlocal counter
                    counter += 1
                    return f'<span class="dot">{ar(counter)}</span>'
                out.append(re.sub(r'<span class="dot">[^<]*</span>', repl, part))
        return ''.join(out)
    sections_html = '\n'.join(sections)
    sections_html = renumber_all(sections_html)
    # retirer les compteurs de cours des titres de section : « اسم (7) » → « اسم »
    sections_html = re.sub(r'(<div class="section-title">[^<]*?)\s*\(\d+\)</div>',
                           r'\1</div>', sections_html)
    # compteur réel : nombre de liens (cartes) référencés sur la page
    total_cards = sections_html.count('class="card"')
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>دروس — موقع الشيخ العربي التبّان رحمه الله</title>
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
        <h1>دروس</h1>
        <p class="sub">{ar(total_cards)} درسًا</p>
      </header>
      {sections_html}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''

# ─── Écriture des fichiers ───────────────────────────────────────────────
for i, d in enumerate(data):
    prev = data[i - 1] if i > 0 else None
    nxt = data[i + 1] if i < len(data) - 1 else None
    (OUT / f"{d['num']}.html").write_text(lesson_page(d, prev, nxt, data), encoding='utf-8')

(OUT / 'index.html').write_text(category_page(data), encoding='utf-8')
print('Fichiers écrits dans', OUT)
