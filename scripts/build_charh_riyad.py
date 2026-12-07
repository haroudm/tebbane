#!/usr/bin/env python3
"""Génère « قطوف الرياحين في شرح رياض الصالحين » (د. كمال الحوت) — 65 leçons.
Non lié (accès direct). Une leçon = un باب (ou l'introduction)."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/CHARH RIYAD SAALIHIINE_ocr_gemini.md')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'charh-riyad'
OUT.mkdir(parents=True, exist_ok=True)

SERIES = 'قطوف الرياحين في شرح رياض الصالحين'
AUTHOR = 'الدكتور كمال الحوت'

DIAC = str.maketrans({c: None for c in 'ًٌٍَُِّْٰ'})
DIAC_RE = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIAC_RE.sub('', s)


# (titre sans tachkeel, ligne de début 1-indexée) — 65 leçons
LESSONS = [
    ('المقدمة وترجمة النووي ومقدمة المؤلف', 1),
    ('الإخلاص وإحضار النية', 785),
    ('التوبة', 1384),
    ('الصبر', 1572),
    ('الصدق', 3713),
    ('المراقبة', 4100),
    ('التقوى', 4454),
    ('اليقين والتوكل', 4625),
    ('الاستقامة', 5121),
    ('التفكر في عظيم مخلوقات الله تعالى', 5209),
    ('المبادرة إلى الخيرات', 5263),
    ('المجاهدة', 5467),
    ('الحث على الازدياد من الخير في أواخر العمر', 6083),
    ('بيان كثرة طرق الخير', 6263),
    ('الاقتصاد في العبادة', 6967),
    ('المحافظة على الأعمال', 7498),
    ('الأمر بالمحافظة على السنة وآدابها', 7582),
    ('وجوب الانقياد لحكم الله تعالى', 7944),
    ('النهي عن البدع ومحدثات الأمور', 8001),
    ('من سن سنة حسنة أو سيئة', 8096),
    ('الدلالة على خير والدعاء إلى هدى أو ضلالة', 8249),
    ('التعاون على البر والتقوى', 8399),
    ('النصيحة', 8516),
    ('الأمر بالمعروف والنهي عن المنكر', 8583),
    ('تغليظ عقوبة من أمر بمعروف أو نهى عن منكر', 9110),
    ('الأمر بأداء الأمانة', 9201),
    ('تحريم الظلم والأمر برد المظالم', 9610),
    ('تعظيم حرمات المسلمين وبيان حقوقهم', 10335),
    ('ستر عورات المسلمين والنهي عن إشاعتها', 10761),
    ('قضاء حوائج المسلمين', 10830),
    ('الشفاعة', 10901),
    ('الإصلاح بين الناس', 10947),
    ('فضل ضعفة المسلمين والفقراء', 11227),
    ('ملاطفة اليتيم والبنات وسائر الضعفة', 11550),
    ('الوصية بالنساء', 11890),
    ('حق الزوج على المرأة', 12300),
    ('النفقة على العيال', 12330),
    ('الإنفاق مما يحب ومن الجيد', 12475),
    ('وجوب أمر أهله وأولاده المميزين', 12541),
    ('حق الجار والوصية به', 12701),
    ('بر الوالدين وصلة الأرحام', 12918),
    ('تحريم العقوق وقطيعة الرحم', 13698),
    ('فضل بر أصدقاء الأب والأم والأقارب', 13819),
    ('إكرام أهل بيت رسول الله ﷺ وبيان فضلهم', 14008),
    ('توقير العلماء والكبار وأهل الفضل', 14121),
    ('زيارة أهل الخير ومجالستهم وصحبتهم', 14470),
    ('فضل الحب في الله تعالى والحث عليه', 14858),
    ('علامات حب الله تعالى العبد', 15149),
    ('التحذير من إيذاء الصالحين والضعفة والمساكين', 15354),
    ('إجراء أحكام الناس على الظاهر', 15408),
    ('الخوف', 15572),
    ('الرجاء', 16093),
    ('فضل الرجاء', 17055),
    ('الجمع بين الخوف والرجاء', 17172),
    ('فضل البكاء من خشية الله تعالى', 17249),
    ('فضل الزهد في الدنيا', 17512),
    ('فضل الجوع وخشونة العيش', 18540),
    ('القناعة والعفاف والاقتصاد', 19782),
    ('جواز الأخذ من غير مسألة', 20230),
    ('الحث على الأكل من عمل يده', 20265),
    ('الكرم والجود والإنفاق في وجوه الخير', 20357),
    ('النهي عن البخل والشح', 20886),
    ('الإيثار والمواساة', 20922),
    ('التنافس في أمور الآخرة', 21102),
    ('فضل الغني الشاكر', 21160),
]

LINES = SRC.read_text(encoding='utf-8').splitlines()

DIG = '٠-٩0-9۰-۹'
PAGE_MARK = re.compile(rf'^[{DIG}]{{1,4}}$')
FOOTNOTE = re.compile(rf'^\(\s*[{DIG}]+\s*\).*$')
SKIP_FULL = re.compile(r'^(قطوف الرياحين|في شَرْحِ|جمع|الدّكتور|الجزء|شركة|ملتزم|الطبعة|بسم الله|فهرس).*')
BAB_HEADER = re.compile(rf'^[# ]{{0,4}}[{DIG}]{{1,2}}\s*[-ـ–—]\s*باب')
HADITH_START = re.compile(rf'^[{DIG}]{{1,3}}\s*[-ـ–—]\s+(?!باب)')
STANDALONE_MATN = re.compile(rf'^[{DIG}]{{1,3}}\s*[-ـ–—]\s*(وَعَنْ|عَنْ|قَالَ|وَقَالَ)')
VERSE_START = re.compile(r'^(قال الله تعالى|قال تعالى)')


def clean(s):
    s = s.strip()
    if not s:
        return None
    if PAGE_MARK.match(s):
        return None
    if FOOTNOTE.match(s):
        return None
    if SKIP_FULL.match(s):
        return None
    if BAB_HEADER.match(s):
        return None
    s = re.sub(r'^#{1,6}\s*', '', s).replace('**', '').strip()
    return s or None


def split_hadith(text):
    """Sépare le matn (fragments entre parenthèses + queue jusqu'à رواه/متفق) du شرح."""
    matn, sharh, depth, buf = [], [], 0, ''
    for ch in text:
        if ch == '(':
            if depth == 0:
                if buf.strip():
                    sharh.append(buf)
                buf = ''
            else:
                buf += ch
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                matn.append(buf)
                buf = ''
            else:
                buf += ch
        else:
            buf += ch
    if depth > 0:  # parenthèse non fermée : matn jusqu'à la source
        m = re.search(r'(رواه|متفق عليه)', buf)
        if m:
            matn.append(buf[:m.start()].lstrip('(').strip())
            matn.append(buf[m.start():].strip())
        else:
            matn.append(buf.lstrip('(').strip())
    else:
        if buf.strip():
            sharh.append(buf)
    matn_txt = ' '.join(p.strip() for p in matn if p.strip())
    sharh_txt = ' '.join(p.strip() for p in sharh if p.strip())
    return matn_txt, sharh_txt


def extract(start_1, end_1):
    cl = [c for c in (clean(LINES[i]) for i in range(start_1 - 1, end_1 - 1)) if c]
    blocks = []
    buf = []

    def flush():
        if buf:
            blocks.append(('txt', ' '.join(buf)))
            buf.clear()

    i = 0
    while i < len(cl):
        s = cl[i]
        if HADITH_START.match(s):
            flush()
            if STANDALONE_MATN.match(s) and len(DIAC_RE.findall(s)) >= 5:
                # matn autonome (vocalisé) : redondant avec les fragments parenthésés → on le saute
                h = []
                i += 1
            else:
                h = [s]
                i += 1
            while i < len(cl) and not HADITH_START.match(cl[i]) and not VERSE_START.match(cl[i]):
                h.append(cl[i])
                i += 1
            matn, sharh = split_hadith(' '.join(h))
            if matn:
                blocks.append(('matn', matn))
            if sharh:
                blocks.append(('txt', sharh))
            continue
        buf.append(s)
        i += 1
    flush()
    return blocks


def highlight_verses(s):
    s = H.escape(s)
    return re.sub(r'﴿[^﴾]*﴾', lambda m: f'<span class="q">{m.group(0)}</span>', s)


def render(blocks):
    html = []
    for typ, txt in blocks:
        if typ == 'matn':
            html.append('<div class="matn">' + highlight_verses(txt) + '</div>')
        else:
            html.append('<p>' + highlight_verses(txt) + '</p>')
    return '\n'.join(html)


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52; --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%,#f3ead5 0%,var(--cream) 46%); color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2.1; overflow-x:hidden; }
      .frame { max-width:780px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; gap:.75rem; padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      header { text-align:center; margin-bottom:1.6rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.8; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap; padding:.6rem .8rem; margin-bottom:1rem; border:1px solid var(--border); border-radius:10px; background:var(--card); }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none; background:var(--green); color:#fff; border-radius:8px; }
      .vnav a.disabled { opacity:.4; pointer-events:none; }
      article { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:1.5rem 1.4rem; font-size:1.08rem; text-align:justify; }
      article p { margin:.65rem 0; color:#44403c; }
      .matn { margin:.9rem 0; padding:.8rem 1rem; background:#eef6ef; border:1px solid #bcd9c6; border-radius:10px; color:#1a5c3a; font-weight:600; }
      .q { color:#166534; font-weight:700; }
      .topics { display:grid; gap:.5rem; }
      .card { display:flex; gap:.7rem; align-items:center; background:var(--card); border:1px solid var(--border); border-radius:12px; padding:.6rem .9rem; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .dot { flex:0 0 auto; width:1.9rem; height:1.9rem; display:flex; align-items:center; justify-content:center; border-radius:50%; background:var(--green); color:#fff; font-size:.8rem; }
      .card .label { font-weight:600; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""


def page(d, prev, nxt):
    prev_html = f'<a href="{prev}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    body = render(d['blocks'])
    return ('<!doctype html>\n<html lang="ar" dir="rtl">\n<head>\n'
            '    <meta charset="utf-8" />\n'
            '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n'
            f'    <title>{H.escape(d["title"])} — {H.escape(SERIES)}</title>\n'
            '    <link rel="preconnect" href="https://fonts.googleapis.com" />\n'
            '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
            '    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />\n'
            f'    <style>{CSS}\n    </style>\n'
            '  <link rel="icon" href="/favicon.png" type="image/png"></head>\n<body>\n'
            '    <div class="frame">\n'
            '      <nav class="top"><a href="/">→ الرئيسية</a><a href="/charh-riyad/">↑ ' + H.escape(SERIES) + '</a></nav>\n'
            '      <header><img src="/logo2.jpg" alt="الشعار" style="display:block;margin:0 auto .8rem;width:100%;max-width:640px;height:auto;">\n'
            '        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>\n'
            f'        <h1>{H.escape(d["title"])}</h1>\n'
            f'        <p class="sub">{H.escape(SERIES)} — {H.escape(AUTHOR)}</p>\n'
            '      </header>\n'
            f'      <div class="vnav">{prev_html}<a href="/charh-riyad/">↑ الفهرس</a>{next_html}</div>\n'
            f'      <article>\n{body}\n      </article>\n'
            f'      <div class="vnav" style="position:static;">{prev_html}<a href="/charh-riyad/">↑ الفهرس</a>{next_html}</div>\n'
            '      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>\n'
            '    </div>\n</body>\n</html>\n')


def index_page(titles):
    cards = '\n'.join(
        f'<a class="card" href="{i+1}.html"><span class="dot">{ar(i+1)}</span><span class="label">{H.escape(t)}</span></a>'
        for i, t in enumerate(titles))
    return ('<!doctype html>\n<html lang="ar" dir="rtl">\n<head>\n'
            '    <meta charset="utf-8" />\n'
            '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n'
            f'    <title>{H.escape(SERIES)}</title>\n'
            '    <link rel="preconnect" href="https://fonts.googleapis.com" />\n'
            '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
            '    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />\n'
            f'    <style>{CSS}\n    </style>\n'
            '  <link rel="icon" href="/favicon.png" type="image/png"></head>\n<body>\n'
            '    <div class="frame">\n'
            '      <nav class="top"><a href="/">→ الرئيسية</a></nav>\n'
            '      <header><img src="/logo2.jpg" alt="الشعار" style="display:block;margin:0 auto .8rem;width:100%;max-width:640px;height:auto;">\n'
            '        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>\n'
            f'        <h1>{H.escape(SERIES)}</h1>\n'
            f'        <p class="sub">{H.escape(AUTHOR)} — {ar(len(titles))} درسًا</p>\n'
            '      </header>\n'
            f'      <div class="topics">\n{cards}\n      </div>\n'
            '      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>\n'
            '    </div>\n</body>\n</html>\n')


def build():
    data = []
    for i, (title, start) in enumerate(LESSONS):
        end = LESSONS[i + 1][1] if i + 1 < len(LESSONS) else (21289 + 1)
        blocks = extract(start, end)
        data.append({'n': i + 1, 'title': title, 'blocks': blocks})

    if '--dry-run' in __import__('sys').argv:
        for d in data:
            print(f'[{d["n"]:2d}] {d["title"][:38]:<40} | {len(d["blocks"]):4d} blocs')
        return

    import glob as _glob
    for f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(f).unlink()
    for i, d in enumerate(data):
        prev = i if i > 0 else None
        nxt = i + 2 if i + 1 < len(data) else None
        (OUT / f'{d["n"]}.html').write_text(page(d, prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page([d['title'] for d in data]), encoding='utf-8')
    print(f'{len(data)} leçons écrites dans {OUT}')


if __name__ == '__main__':
    build()
