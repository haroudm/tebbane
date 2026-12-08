#!/usr/bin/env python3
"""Riyad as-Salihin — Lot 1 (nouvelle approche : 3 niveaux par hadith).

Une leçon = un hadith, trois onglets :
  - متن      : le texte du hadith (رياض الصالحين, Shamela)
  - شرح      : la transcription orale nettoyée (نزهة الطالبين — وليد السمامعة)
  - لغوي     : le commentaire linguistique formel (قطوف الرياحين — كمال الحوت)

Lot 1 = introduction (épisodes 1-2) + باب الإخلاص (hadiths 1-12) + باب التوبة
(hadiths 13-15).
"""
import re
import html as H
from pathlib import Path

OCR = Path('/media/malek/DONNEES/pydev/ocr/data_out/riyadassaalihiin')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'riyad-salihin'
OUT.mkdir(parents=True, exist_ok=True)

MATN = OCR / 'رياض الصاحين (1).md'
CHARH = OCR / 'CHARH RIYAD SAALIHIINE_ocr_gemini.md'
EPISODES = sorted(OCR.glob('0*.md'))

SERIES = 'رياض الصالحين'
SUB = 'متن — شرح — لغوي'

# ─── Normalisation ───────────────────────────────────────────────────────
DIG = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')

def ndigits(s: str) -> str:
    return s.translate(DIG)

DIAC_RE = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')

def strip_tashkeel(s: str) -> str:
    return DIAC_RE.sub('', s)

# normalisation de matching : tachkeel + alef/hamza/ya/waw unifiés, espaces conservés
def match_norm(s: str) -> str:
    import unicodedata
    out = []
    for c in strip_tashkeel(s):
        if unicodedata.category(c) in ('Mn', 'Me'):
            continue
        if c in 'أإآٱا':
            out.append('ا')
        elif c in 'ىي':
            out.append('ي')
        elif c in 'ءئؤ':
            continue
        elif c in 'ۥۦ':
            continue
        else:
            out.append(c)
    return ' '.join(''.join(out).split())


# ─── Matn (رياض الصالحين) ────────────────────────────────────────────────
def parse_matn():
    lines = MATN.read_text(encoding='utf-8').splitlines()
    chapters = {}   # chapter_num -> {'title': ..., 'intro': [...]}
    hadiths = {}    # global_num -> {'chapter':..., 'matn':..., 'raw':...}
    cur_chapter = None
    cur_hadith = None
    chapter_intro = []
    in_intro = False

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        # page marker
        if re.match(r'^\*{3}\(\d+/\d+\)\*{3}$', line):
            continue
        # chapter title: **N- باب ...
        m = re.match(r'^\*{2}(\d+)- باب (.*?)\*{2}$', line)
        if m:
            cn = int(m.group(1))
            title = m.group(2).strip()
            chapters[cn] = {'title': title, 'intro': []}
            cur_chapter = cn
            cur_hadith = None
            in_intro = True
            chapter_intro = []
            continue
        # hadith: **N/M- ...
        m = re.match(r'^\*{2}(\d+)/\s*(\d+)\s*[-–—]?\s*(.*?)\*{2}$', line)
        if m:
            cn = int(m.group(1))
            gn = int(m.group(2))
            text = m.group(3).strip()
            # fermer l'intro du chapitre en cours
            if cur_chapter is not None and in_intro and chapter_intro:
                chapters[cur_chapter]['intro'] = chapter_intro
                in_intro = False
            hadiths[gn] = {'chapter': cn, 'matn': text, 'raw': text}
            cur_hadith = gn
            continue
        # continuation (ligne **...** sans numéro) : rattachée au hadith/intro courant
        m = re.match(r'^\*{2}(.*?)\*{2}$', line)
        if m:
            cont = m.group(1).strip()
            if cur_hadith is not None:
                hadiths[cur_hadith]['matn'] += ' ' + cont
            elif in_intro:
                chapter_intro.append(cont)
            continue
    if cur_chapter is not None and chapter_intro:
        chapters[cur_chapter]['intro'] = chapter_intro
    return chapters, hadiths


# ─── Charh formel (قطوف الرياحين) ────────────────────────────────────────
def parse_charh():
    lines = CHARH.read_text(encoding='utf-8').splitlines()
    # commentaires linguistiques : « N - (وعن » / « N - (عن » (N global, « ه »=٥)
    starts = {}   # gn -> line_index
    for i, raw in enumerate(lines):
        t = ndigits(raw.strip())
        t = re.sub(r'^ه\s*[-–—]', '5 -', t)  # « ه » lu pour « ٥ »
        m = re.match(r'^(\d{1,3})\s*[-–—]\s*\(\s*(وَعَنْ|وعن|عَنْ|عن)\b', t)
        if m:
            gn = int(m.group(1))
            if gn not in starts and 1 <= gn <= 2000:
                starts[gn] = i
    gns = sorted(n for n in starts if 1 <= n <= 20)  # 16+ servent de bornes
    result = {}
    for k, gn in enumerate(gns):
        if gn > 15:
            continue
        s = starts[gn]
        e = starts[gns[k + 1]] if k + 1 < len(gns) else s + 400
        result[gn] = '\n'.join(lines[s:e])
    # hadith 1 : commentaire sans marqueur — depuis « ### باب الإخلاص » jusqu'au commentaire 2
    if 2 in starts:
        chap = next((i for i in range(starts[2]) if ndigits(lines[i].strip()).startswith('### باب')), 0)
        result[1] = '\n'.join(lines[chap:starts[2]])
    return result


# ─── Oral (نزهة الطالبين) — mapping par marqueurs « الحديث N » ─────────────
ORDINALS = {
    'الأول': 1, 'الاول': 1, 'الثاني': 2, 'الثالث': 3, 'الرابع': 4, 'الخامس': 5,
    'السادس': 6, 'السابع': 7, 'الثامن': 8, 'التاسع': 9, 'العاشر': 10,
    'الحادي عشر': 11, 'الثاني عشر': 12, 'الثالث عشر': 13, 'الرابع عشر': 14, 'الخامس عشر': 15,
}
ORDINAL_KEYS = sorted(ORDINALS, key=len, reverse=True)
MARKER = re.compile(r'الحديث\s+(' + '|'.join(re.escape(k) for k in ORDINAL_KEYS) + r')')

# affectation manuelle hadith -> épisode(s) (d'après l'analyse des transcriptions)
ORAL_MAP = {
    1: [3],
    2: [4],
    3: [4],
    4: [4],
    5: [4],
    6: [5],
    7: [5],
    8: [6],
    9: [6],
    10: [6],
    11: [7],
    12: [8, 9],
    13: [10],
    14: [10],
    15: [10],
}


def clean_oral(text: str) -> str:
    # retirer les marqueurs d'annotation
    text = re.sub(r'\[تكرار\].*?\[/تكرار\]', '', text, flags=re.S)
    text = re.sub(r'\[قراءة نص\]', '', text)
    text = re.sub(r'\[/قراءة نص\]', '', text)
    text = re.sub(r'\[.*?\]', '', text)  # tout marqueur résiduel
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def load_episode(n: int) -> str:
    f = next((p for p in EPISODES if f'الحلقة {n} ' in p.name or p.name.startswith(f'{n:03d}_')), None)
    if f is None:
        return ''
    raw = f.read_text(encoding='utf-8')
    lines = raw.splitlines()
    out = []
    for l in lines:
        s = l.strip()
        if s.startswith('#'):
            continue  # titre de l'épisode
        if s.startswith('**') and s.endswith('**') and ('السمامعة' in s or '2020' in s):
            continue  # ligne auteur/date
        out.append(l)
    return '\n'.join(out)


def parse_oral(hadiths):
    ep_text = {}
    ep_markers = {}  # n -> [(char_pos, gn)] triés
    for n in range(1, 11):
        t = load_episode(n)
        ep_text[n] = t
        ms = sorted((m.start(), ORDINALS[m.group(1)]) for m in MARKER.finditer(t))
        ep_markers[n] = ms

    result = {}
    for gn in sorted(hadiths):
        chunks = []
        for n in ORAL_MAP.get(gn, []):
            t = ep_text.get(n, '')
            ms = ep_markers.get(n, [])
            # dernière occurrence du marqueur : l'intro peut citer le hadith,
            # puis le sheikh le relit avant d'en donner le commentaire
            segs = []
            for i, (pos, mgn) in enumerate(ms):
                if mgn == gn:
                    end = ms[i + 1][0] if i + 1 < len(ms) else len(t)
                    segs.append(t[pos:end])
            seg = segs[-1] if segs else None
            if seg is not None:
                chunks.append(seg)
            elif not ms:
                # épisode de continuation (aucun marqueur) : tout l'épisode
                chunks.append(t)
        result[gn] = '\n\n'.join(clean_oral(c) for c in chunks if clean_oral(c))
    return result


# ─── HTML ─────────────────────────────────────────────────────────────────
PAGE_CSS = """
:root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52; --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
* { box-sizing:border-box; }
body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%,#f3ead5 0%,var(--cream) 46%); color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2.1; overflow-x:hidden; }
.frame { max-width:820px; margin:0 auto; padding:2rem 1.25rem 4rem; }
nav.top { display:flex; justify-content:space-between; gap:.75rem; padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
header { text-align:center; margin-bottom:1.4rem; }
.basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.8; }
.sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
.vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap; padding:.6rem .8rem; margin-bottom:1rem; border:1px solid var(--border); border-radius:10px; background:var(--card); }
.vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none; background:var(--green); color:#fff; border-radius:8px; }
.sec-title { margin:1.5rem 0 .6rem; padding:.55rem 1rem; border-radius:9px; font-size:1.15rem; font-weight:700; }
.sec-matn { background:#eef6ef; color:#1a5c3a; border:1px solid #bcd9c6; }
.sec-sharh { background:#eaf2fb; color:#1e4e79; border:1px solid #bcd3e8; }
.sec-lughawi { background:#f6efe4; color:#7a5c20; border:1px solid #e0d4b4; }
.sec-sub { display:block; font-size:.78rem; font-weight:400; color:#7a6f58; margin-top:.1rem; }
article { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:1.5rem 1.4rem; font-size:1.08rem; text-align:justify; }
article p { margin:.7rem 0; color:#44403c; }
.matn { background:#eef6ef; border:1px solid #bcd9c6; border-radius:10px; padding:.8rem 1rem; color:#1a5c3a; font-weight:600; }
.oral { white-space:pre-wrap; }
.oral p { margin:.6rem 0; }
.q { color:#166534; font-weight:700; }
.chapter-ayah { background:#f6f1e3; border:1px solid #e0d4b4; border-radius:10px; padding:.7rem 1rem; margin-bottom:1rem; color:#5c5238; }
footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""

def para_html(text: str) -> str:
    text = H.escape(text)
    text = re.sub(r'\n{2,}', '</p><p>', text)
    return f'<p>{text}</p>'

TABS_JS = """<script>
(function(){var b=document.querySelectorAll('.tabs button');var p={matn:document.getElementById('pane-matn'),sharh:document.getElementById('pane-sharh'),lughawi:document.getElementById('pane-lughawi')};
b.forEach(function(x){x.addEventListener('click',function(){b.forEach(function(y){y.classList.remove('active');});x.classList.add('active');
for(var k in p){p[k].classList.remove('active');}p[x.dataset.pane].classList.add('active');});});})();
</script>"""

def lesson_html(gn, title, matn_html, oral_html, ling_html, prev_href, next_href, chapter_ayah=''):
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{H.escape(title)} — {SERIES}</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
<style>{PAGE_CSS}</style>
<link rel="icon" href="/favicon.png" type="image/png">
</head>
<body>
<div class="frame">
<nav class="top"><a href="/">→ الرئيسية</a><a href="/riyad-salihin/">↑ {SERIES}</a></nav>
<header>
<img src="/logo2.jpg" alt="الشعار" style="display:block;margin:0 auto .8rem;width:100%;max-width:640px;height:auto;">
<div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
<h1>{H.escape(title)}</h1>
<p class="sub">{SERIES} — {SUB}</p>
</header>
<div class="vnav"><a href="{prev_href}">← السابق</a><a href="/riyad-salihin/">↑ الفهرس</a><a href="{next_href}">التالي →</a></div>
<article>
<section>
<h2 class="sec-title sec-matn">المتن<span class="sec-sub">الإمام النووي</span></h2>
{chapter_ayah}{matn_html}
</section>
<section>
<h2 class="sec-title sec-sharh">الشيخ وليد<span class="sec-sub">نزهة الطالبين بشرح رياض الصالحين</span></h2>
<div class="oral">{oral_html}</div>
</section>
<section>
<h2 class="sec-title sec-lughawi">د. كمال الحوت<span class="sec-sub">قطوف الرياحين في شرح رياض الصالحين</span></h2>
{ling_html}
</section>
</article>
<footer>الرياض الصالحين — الإمام النووي · الشرح: د. وليد السمامعة · اللغوي: د. كمال الحوت</footer>
</div>
</body>
</html>
"""


TITLES = {
    1: 'إنما الأعمال بالنيات',
    2: 'يغزو جيش الكعبة',
    3: 'لا هجرة بعد الفتح',
    4: 'إن بالمدينة لرجالا',
    5: 'لك ما نويت يا يزيد',
    6: 'إنك لن تنفق نفقة تبتغي بها وجه الله',
    7: 'إن الله لا ينظر إلى أجسامكم',
    8: 'من قاتل لتكون كلمة الله هي العليا',
    9: 'إذا التقى المسلمان بسيفيهما',
    10: 'صلاة الرجل في جماعة',
    11: 'إن الله كتب الحسنات والسيئات',
    12: 'انطلق ثلاثة نفر ممن كان قبلكم',
    13: 'إني لأستغفر الله في اليوم أكثر من سبعين مرة',
    14: 'يا أيها الناس توبوا إلى الله',
    15: 'لله أفرح بتوبة عبده',
}


def hadith_title(gn):
    return TITLES.get(gn, f'الحديث {gn}')


def main():
    chapters, hadiths = parse_matn()
    ling = parse_charh()
    oral = parse_oral(hadiths)

    lessons = []  # (filename, title, gn or None for intro)
    lessons.append(('0.html', 'المقدمة والتعريف بالإمام النووي', None))
    for gn in range(1, 16):
        lessons.append((f'{gn}.html', hadith_title(gn), gn))

    # intro : explication détaillée = introduction du charh (قطوف الرياحين)
    charh_lines = CHARH.read_text(encoding='utf-8').splitlines()
    charh_intro = []
    for i, l in enumerate(charh_lines):
        if re.match(r'^[٠-٩0-9]+\s*[-–—]\s*باب', ndigits(l.strip())):
            break
        charh_intro.append(l)
    intro_ling = '\n'.join(charh_intro)

    # intro orale (épisodes 1-2)
    intro_oral = clean_oral(load_episode(1) + '\n\n' + load_episode(2))
    # matn : مقدمة المؤلف
    intro_matn = None
    # chercher la section مقدمة dans le matn (avant le 1er باب)
    matn_lines = MATN.read_text(encoding='utf-8').splitlines()
    for i, l in enumerate(matn_lines):
        if 'باب' in l and re.match(r'^\*{2}\d+- باب', l.strip()):
            intro_matn = '\n'.join(matn_lines[:i])
            break
    intro_matn = intro_matn or ''
    intro_matn = re.sub(r'^\*{3}\(.*?\)\*{3}\s*$', '', intro_matn, flags=re.M)
    intro_matn = re.sub(r'\*{2}', '', intro_matn)
    # ne garder que la مقدمة المؤلف (après la table de métadonnées Shamela)
    idx = intro_matn.find('مقدمة المؤلف')
    if idx >= 0:
        intro_matn = intro_matn[idx:]

    def render_matn(gn):
        ch = hadiths[gn]['chapter']
        ayah = ''
        if ch in chapters and chapters[ch]['intro']:
            ayah = '<div class="chapter-ayah">' + H.escape(' '.join(chapters[ch]['intro'])) + '</div>'
        m = H.escape(strip_tashkeel(hadiths[gn]['matn']))
        return ayah + f'<div class="matn">{m}</div>'

    def render_ling(gn):
        t = ling.get(gn, '')
        if not t:
            return '<p>لا يوجد شرح لغوي لهذا الحديث.</p>'
        return para_html(t)

    def render_oral(gn):
        t = oral.get(gn, '')
        if not t:
            return '<p>لا توجد حلقة صوتية لهذا الحديث.</p>'
        return para_html(t)

    n = len(lessons)
    for i, (fname, title, gn) in enumerate(lessons):
        prev_href = lessons[i-1][0] if i > 0 else fname
        next_href = lessons[i+1][0] if i < n-1 else fname
        if gn is None:
            m = f'<div class="matn">{H.escape(intro_matn)}</div>'
            o = para_html(intro_oral)
            l = para_html(intro_ling)
            html = lesson_html(gn, title, m, o, l, prev_href, next_href)
        else:
            html = lesson_html(gn, title, render_matn(gn), render_oral(gn), render_ling(gn), prev_href, next_href)
        (OUT / fname).write_text(html, encoding='utf-8')
        print('écrit', fname, title[:50])

    # index
    cards = '\n'.join(
        f'<a class="card" href="{fname}"><span class="dot">{i}</span><span class="label">{H.escape(title)}</span></a>'
        for i, (fname, title, gn) in enumerate(lessons)
    )
    index = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{SERIES} — الفهرس</title>
<link rel="preconnect" href="https://fonts.googleapis.com" /><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
<style>{PAGE_CSS} .topics{{display:grid;gap:.5rem;}} .card{{display:flex;gap:.7rem;align-items:center;background:var(--card);border:1px solid var(--border);border-radius:12px;padding:.6rem .9rem;text-decoration:none;color:var(--ink);}} .card:hover{{transform:translateY(-2px);border-color:var(--gold);}} .dot{{flex:0 0 auto;width:1.9rem;height:1.9rem;display:flex;align-items:center;justify-content:center;border-radius:50%;background:var(--green);color:#fff;font-size:.8rem;}} .card .label{{font-weight:600;}}</style>
<link rel="icon" href="/favicon.png" type="image/png"></head>
<body><div class="frame">
<nav class="top"><a href="/">→ الرئيسية</a></nav>
<header><div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div><h1>{SERIES}</h1><p class="sub">{SUB} — الدفعة الأولى</p></header>
<div class="topics">{cards}</div>
<footer>{SERIES} — الإمام النووي</footer>
</div></body></html>
"""
    (OUT / 'index.html').write_text(index, encoding='utf-8')
    print('écrit index.html')


if __name__ == '__main__':
    main()
