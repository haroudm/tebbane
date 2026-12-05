#!/usr/bin/env python3
"""Génère « الصراط المستقيم » (الشيخ عبد الله الهرري) — 49 leçons couvrant
tout le livre. Texte avec tachkeel conservé, titres sans tachkeel.
Pages non liées pour validation."""
import re
import html as H
import sys
import glob as _glob
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC = [p for p in Path('/media/malek/DONNEES/pydev/ocr/data_out').iterdir()
       if 'صراط' in p.name][0]
OUT = ROOT / 'sirat'
OUT.mkdir(parents=True, exist_ok=True)

BOOK_TITLE = 'أساس التوحيد'
AUTHOR = 'الشيخ بن يوسف'

DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)


# ─── 49 leçons : (ligne de départ 1-indexée, titre sans tachkeel) ─────────
LESSONS = [
    (77, 'أساس التوحيد وأعظم حقوق الله على عباده'),
    (103, 'معنى الشهادتين'),
    (138, 'الفرض على كل مكلف'),
    (147, 'لا دين صحيح إلا الإسلام'),
    (175, 'حكم من يدعي الإسلام لفظا وهو مناقض له معنى'),
    (201, 'بيان أقسام الكفر'),
    (291, 'ما يستثنى من ألفاظ الكفر القولي'),
    (439, 'فائدة مهمة وعود إلى تقسيم الكفر'),
    (521, 'الوقاية من النار'),
    (538, 'ما جاء في بدء الخلق'),
    (568, 'قدم الله ليس زمانيا'),
    (591, 'تنزيه الله عن المكان وتصحيح وجوده بلا مكان'),
    (791, 'صفات الله الثلاث عشر'),
    (807, 'الوجود والقدم والبقاء'),
    (844, 'السمع والبصر والكلام'),
    (913, 'الإرادة والقدرة والعلم والحياة'),
    (988, 'الوحدانية والقيام بالنفس والمخالفة للحوادث'),
    (1038, 'صفات الله كلها كاملة وسبب نزول الإخلاص'),
    (1109, 'الآيات المحكمات والمتشابهات'),
    (1231, 'تفسير قوله تعالى «من روحنا» و«من روحي»'),
    (1263, 'تفسير قوله تعالى «الرحمن على العرش استوى»'),
    (1360, 'تفسير معية الله المذكورة في القرآن'),
    (1398, 'تفسير «فثم وجه الله» و«الله نور السماوات والأرض»'),
    (1437, 'معنى القدر والإيمان به'),
    (1632, 'تقدير الله لا يتغير'),
    (1662, 'تقسيم الأمور إلى أربعة'),
    (1685, 'توحيد الله في الفعل'),
    (1723, 'الدليل العقلي على فساد قول المعتزلة'),
    (1740, 'الأسباب العادية لا تؤثر والمؤثر الحقيقي هو الله'),
    (1983, 'تنبيه مهم'),
    (2011, 'النبوة والفرق بين الأنبياء والرسل'),
    (2029, 'ما يجب للأنبياء وما يستحيل عليهم'),
    (2043, 'المعجزة'),
    (2067, 'من المعجزات التي حصلت لمن قبل سيدنا محمد'),
    (2085, 'من معجزاته ﷺ'),
    (2133, 'الإسراء والمعراج ورؤية النبي لربه'),
    (2169, 'وجه دلالة المعجزة والسبيل إلى العلم بها'),
    (2189, 'الإيمان بعذاب القبر ونعيمه'),
    (2253, 'حكم منكر عذاب القبر'),
    (2259, 'البعث والحشر والحساب'),
    (2282, 'الميزان والثواب والعقاب'),
    (2309, 'الصراط والحوض'),
    (2334, 'صفة الجنة وصفة جهنم'),
    (2350, 'الشفاعة والروح ورحمة الله'),
    (2408, 'البدعة'),
    (2461, 'إثبات التوسل بالأنبياء والأولياء'),
    (2587, 'التبرك بآثار النبي ﷺ'),
    (2637, 'الاجتهاد والتقليد'),
    (2694, 'الخاتمة وخاتمة الخاتمة'),
]

END_LAST = 2745  # avant le فهرس


def is_run_header(s):
    """En-têtes courants « الصراط المستقيم » (et variantes OCR)."""
    if len(s) > 45:
        return False
    if 'مستقيم' in s:
        return True
    if re.search(r'(صراط|سراط|صرط|سرط|صرام|صالط|راط)', s) and '|' in s:
        return True
    return False


PAGE_NOISE = re.compile(r'^[0-9٠-٩]{1,4}$')


def is_noise(s):
    if not s:
        return True
    if s in ('---', '***', 'C', 'X', 'انتهى الكتاب'):
        return True
    if s.startswith('|') and s.endswith('|'):
        return True
    if s in ('---|---', '| :---: | :---: |'):
        return True
    if PAGE_NOISE.match(s):
        return True
    if is_run_header(s):
        return True
    return False


def is_heading(s):
    return bool(re.match(r'^#{1,4}\s', s))


def extract(start_line, end_line):
    """Retourne une liste de (kind, text) : 'title' (sous-titre) ou 'p' (paragraphe)."""
    lines = SRC.read_text(encoding='utf-8').splitlines()
    body = lines[start_line - 1:end_line - 1]
    out = []
    buf = []
    for ln in body:
        s = ln.strip()
        s = re.sub(r'^#{1,4}\s*', '', s)  # retirer marqueurs de titre
        s = s.replace('**', '')
        if is_noise(s):
            # flush buffer as paragraph
            if buf:
                txt = re.sub(r'\s+', ' ', ' '.join(buf)).strip()
                if txt:
                    out.append(('p', txt))
                buf = []
            continue
        if is_heading(s) or _is_subtitle(s):
            if buf:
                txt = re.sub(r'\s+', ' ', ' '.join(buf)).strip()
                if txt:
                    out.append(('p', txt))
                buf = []
            out.append(('title', s))
            continue
        buf.append(s)
    if buf:
        txt = re.sub(r'\s+', ' ', ' '.join(buf)).strip()
        if txt:
            out.append(('p', txt))
    return out


def _is_subtitle(s):
    """Sous-titre : ligne courte sans ponctuation finale (ex. السَّمْع، البَصَر)."""
    s = s.strip().strip('\"\'«»»').strip()
    if len(s) < 2 or len(s) > 45:
        return False
    if not re.search(r'[\u0621-\u064a]', s):
        return False
    if re.search(r'[.،:؟]$', s):
        return False
    return True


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
      article { font-size:1.08rem; text-align:justify; }
      article p { margin:.5rem 0; }
      .st { margin:1.4rem 0 .5rem; font-size:1.15rem; font-weight:700; color:var(--gold);
        display:flex; align-items:center; gap:.6rem; }
      .st::after { content:''; flex:1; height:1px; background:var(--border); }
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


def lesson_page(idx, title, prev_num, nxt_num):
    start = LESSONS[idx][0]
    end = LESSONS[idx + 1][0] if idx + 1 < len(LESSONS) else END_LAST
    items = extract(start, end)
    phtml = f'<a href="{prev_num}.html">← السابق</a>' if prev_num else '<a class="disabled">← السابق</a>'
    nhtml = f'<a href="{nxt_num}.html">التالي →</a>' if nxt_num else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="/sirat/">↑ {H.escape(BOOK_TITLE)}</a>')
    parts = []
    for kind, text in items:
        if kind == 'title':
            parts.append(f'<div class="st">{H.escape(strip_tashkeel(text))}</div>')
        else:
            parts.append(f'<p>{H.escape(text)}</p>')
    vnav = (f'      <div class="vnav">\n        {phtml}\n'
            f'        <a href="/sirat/">↑ {H.escape(BOOK_TITLE)}</a>\n'
            f'        {nhtml}\n      </div>')
    body = '      <article>\n' + '\n'.join(parts) + '\n      </article>'
    return _shell(title, f'{H.escape(BOOK_TITLE)} — {H.escape(AUTHOR)}', nav, vnav + '\n' + body)


def index_page(total):
    cards = '\n'.join(
        f'<a class="card" href="{i}.html"><span class="dot">{ar(i)}</span>'
        f'<span class="label">{H.escape(LESSONS[i-1][1])}</span></a>'
        for i in range(1, total + 1))
    nav = f'<a href="/">→ الرئيسية</a>'
    notice = ''
    body = notice + f'      <div class="topics">\n{cards}\n      </div>'
    return _shell(BOOK_TITLE, f'{H.escape(AUTHOR)} — {ar(total)} درسًا', nav, body)


if __name__ == '__main__':
    if '--dry-run' in sys.argv:
        for i, (s, t) in enumerate(LESSONS, 1):
            end = LESSONS[i][0] if i < len(LESSONS) else END_LAST
            items = extract(s, end)
            nch = sum(len(x[1]) for x in items)
            print(f'[{i:2d}] {t[:45]:<45} | {nch:>5}c | {len(items)} blocs')
        sys.exit(0)

    for f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(f).unlink()
    for i, (s, t) in enumerate(LESSONS):
        prev = i if i > 0 else None
        nxt = i + 2 if i + 1 < len(LESSONS) else None
        (OUT / f'{i+1}.html').write_text(lesson_page(i, t, prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page(len(LESSONS)), encoding='utf-8')
    print(f'{len(LESSONS)} leçons écrites dans {OUT}')
