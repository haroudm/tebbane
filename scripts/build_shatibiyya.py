#!/usr/bin/env python3
"""Génère « متن الشاطبية — حرز الأماني » (الإمام الشاطبي) — une leçon par باب/سورة.
Vers sans tachkeel, numérotés, un vers par ligne. Non lié (validation)."""
import re
import html as H
import sys
import glob as _glob
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC = [p for p in Path('/media/malek/DONNEES/pydev/ocr/data_out').iterdir()
       if 'شاطب' in p.name][0]
OUT = ROOT / 'shatibiyya'
OUT.mkdir(parents=True, exist_ok=True)

BOOK_TITLE = 'متن الشاطبية — حرز الأماني'
AUTHOR = 'الإمام الشاطبي (القاسم بن فيره)'

DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIAC.sub('', s)


# ─── leçons : (ligne de départ 1-indexée, titre sans tachkeel) ────────────
LESSONS = [
    (3, 'خطبة الكتاب'),
    (149, 'باب الاستعاذة'),
    (157, 'باب البسملة'),
    (168, 'سورة أم القرآن'),
    (183, 'باب الإدغام الكبير'),
    (212, 'باب إدغام الحرفين المتقاربين في كلمة'),
    (253, 'باب هاء الكناية'),
    (269, 'باب المد والقصر'),
    (289, 'باب الهمزتين من كلمة'),
    (321, 'باب الهمزتين من كلمتين'),
    (349, 'باب الهمز المفرد'),
    (377, 'باب نقل حركة الهمزة إلى الساكن قبلها'),
    (397, 'باب وقف حمزة وهشام على الهمز'),
    (428, 'باب الإظهار والإدغام'),
    (435, 'أحكام الدال والتاء واللام'),
    (473, 'باب حروف قربت مخارجها'),
    (495, 'باب أحكام النون الساكنة والتنوين'),
    (501, 'باب الفتح والإمالة وبين اللفظين'),
    (563, 'باب مذهب الكسائي في إمالة هاء التأنيث'),
    (573, 'باب مذاهبهم في الراءات'),
    (601, 'باب اللامات'),
    (613, 'باب الوقف على أواخر الكلم'),
    (630, 'باب الوقف على مرسوم الخط'),
    (660, 'باب مذاهبهم في ياءات الإضافة'),
    (723, 'باب ياءات الزوائد'),
    (768, 'سورة البقرة'),
    (931, 'سورة آل عمران'),
    (1022, 'سورة النساء'),
    (1058, 'سورة المائدة'),
    (1082, 'سورة الأنعام'),
    (1146, 'سورة الأعراف'),
    (1188, 'سورة الأنفال'),
    (1204, 'سورة التوبة'),
    (1222, 'سورة يونس'),
    (1250, 'سورة هود'),
    (1273, 'سورة يوسف'),
    (1294, 'سورة الرعد'),
    (1315, 'سورة إبراهيم'),
    (1327, 'سورة الحجر'),
    (1339, 'سورة النحل'),
    (1352, 'سورة الإسراء'),
    (1372, 'سورة الكهف'),
    (1423, 'سورة مريم'),
    (1439, 'سورة طه'),
    (1460, 'سورة الأنبياء'),
    (1476, 'سورة الحج'),
    (1499, 'سورة المؤمنون'),
    (1509, 'سورة النور'),
    (1525, 'سورة الفرقان'),
    (1537, 'سورة الشعراء'),
    (1543, 'سورة النمل'),
    (1568, 'سورة القصص'),
    (1582, 'سورة العنكبوت'),
    (1595, 'سورة الروم إلى سورة سبأ'),
    (1619, 'سورة سبأ وفاطر'),
    (1637, 'سورة يس'),
    (1653, 'سورة الصافات'),
    (1668, 'سورة ص'),
    (1675, 'سورة الزمر'),
    (1690, 'سورة المؤمن'),
    (1702, 'سورة فصلت'),
    (1712, 'سورة الشورى والزخرف والدخان'),
    (1742, 'سورة الشريعة والأحقاف'),
    (1758, 'سورة محمد إلى سورة الرحمن'),
    (1782, 'سورة الرحمن'),
    (1796, 'سورة الواقعة والحديد'),
    (1810, 'سورة المجادلة إلى سورة ن'),
    (1830, 'سورة ن إلى سورة القيامة'),
    (1848, 'سورة القيامة إلى سورة النبأ'),
    (1865, 'سورة النبأ إلى سورة العلق'),
    (1903, 'سورة العلق إلى آخر القرآن'),
    (1921, 'باب التكبير'),
    (1947, 'باب مخارج الحروف وصفاتها والخاتمة'),
]

END_LAST = 2004  # avant « تم »

VERSE_NUM = re.compile(r'^([0-9٠-٩۰-۹]{1,4})\s*[-–]\s*(.*)$')
VERSE_DASH = re.compile(r'^[-–]\s*(.*)$')
PAGE = re.compile(r'^[-–]\s*[0-9٠-٩۰-۹]{1,3}\s*[-–]$')


def extract_verses(start_line, end_line):
    lines = SRC.read_text(encoding='utf-8').splitlines()
    body = lines[start_line - 1:end_line - 1]
    verses = []
    cur = None  # {'num': str, 'text': str}
    for ln in body:
        s = ln.strip()
        s = re.sub(r'^#{1,4}\s*', '', s).replace('**', '')
        if not s:
            continue
        if PAGE.match(s):
            continue
        m = VERSE_NUM.match(s)
        if m:
            if cur:
                verses.append(cur)
            num = m.group(1)
            text = m.group(2).strip()
            cur = {'num': num, 'text': text}
            continue
        m2 = VERSE_DASH.match(s)
        if m2:
            if cur:
                verses.append(cur)
            cur = {'num': '', 'text': m2.group(1).strip()}
            continue
        # ligne de continuation (2e hémistiche) ou titre
        if cur is not None and re.search(r'[\u0621-\u064a]', s):
            cur['text'] = cur['text'] + ' ' + s
            continue
    if cur:
        verses.append(cur)
    # nettoyer : sans tachkeel, espaces normaux
    out = []
    for v in verses:
        txt = strip_tashkeel(v['text'])
        txt = re.sub(r'\s+', ' ', txt).strip()
        if txt:
            out.append({'num': v['num'], 'text': txt})
    return out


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
      article { background:var(--card); border:1px solid var(--border); border-radius:14px;
        padding:1.5rem 1.4rem; }
      .bait { margin:.35rem 0; padding:.3rem .4rem; border-bottom:1px dashed var(--border); text-align:justify; }
      .bait:last-child { border-bottom:none; }
      .bait .n { color:var(--gold); font-weight:700; margin-inline-end:.4rem; }
      .audio { margin:0 auto 1.4rem; max-width:620px; background:var(--card);
        border:1px solid var(--border); border-radius:12px; padding:1rem 1.1rem; text-align:center; }
      .audio .alabel { font-size:.95rem; color:var(--green-dark); font-weight:700; margin-bottom:.5rem; }
      .audio audio { width:100%; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .topics { display:grid; gap:.7rem; }
      .card { display:flex; align-items:center; gap:.8rem; padding:.8rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; min-width:2.2rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; padding:0 .4rem; }
      .card .label { font-size:1rem; font-weight:600; }
"""


def _shell(title, sub_html, nav_html, body_html, audio_html=''):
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
            + audio_html + body_html + '\n'
            '      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>\n'
            '    </div>\n'
            '  </body>\n'
            '</html>\n')


AUDIO_SUBS = {
    15: [('ذكر ذال إذ', '15-1'),
         ('ذكر دال قد', '15-2'),
         ('ذكر تاء التأنيث', '15-3'),
         ('ذكر لام هل وبل', '15-4'),
         ('اتفاقهم في إدغام إذ وقد وتاء التأنيث وهل وبل', '15-5')],
    73: [('باب مخارج الحروف وصفاتها', '73-1'),
         ('خاتمة النظم', '73-2')],
}


def audio_blocks(idx):
    """idx = index 0-based de la leçon ; HTML des lecteurs audio (0, 1 ou plusieurs)."""
    page = idx + 1
    tracks = AUDIO_SUBS.get(page, [('تلاوة', str(page))])
    out = []
    for label, fn in tracks:
        out.append('      <div class="audio">\n'
                   f'        <div class="alabel">🎧 {label}</div>\n'
                   f'        <audio controls preload="none" src="/shatibiyya/audio/{fn}.mp3"></audio>\n'
                   '      </div>')
    return '\n'.join(out)


def lesson_page(idx, title, start, end, prev_num, nxt_num):
    verses = extract_verses(start, end)
    audio = audio_blocks(idx)
    phtml = f'<a href="{prev_num}.html">← السابق</a>' if prev_num else '<a class="disabled">← السابق</a>'
    nhtml = f'<a href="{nxt_num}.html">التالي →</a>' if nxt_num else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="/shatibiyya/">↑ {H.escape(BOOK_TITLE)}</a>')
    baits = '\n'.join(
        f'<div class="bait"><span class="n">{H.escape(v["num"] + " - " if v["num"] else "")}</span>{H.escape(v["text"])}</div>'
        for v in verses)
    vnav = (f'      <div class="vnav">\n        {phtml}\n'
            f'        <a href="/shatibiyya/">↑ {H.escape(BOOK_TITLE)}</a>\n'
            f'        {nhtml}\n      </div>')
    body = '      <article>\n' + baits + '\n      </article>'
    return _shell(title, f'{H.escape(BOOK_TITLE)} — {H.escape(AUTHOR)}', nav, vnav + '\n' + audio + body)


def index_page(lessons):
    cards = '\n'.join(
        f'<a class="card" href="{i}.html"><span class="dot">{ar(i)}</span>'
        f'<span class="label">{H.escape(t)}</span></a>'
        for i, (s, t) in enumerate(lessons, 1))
    nav = f'<a href="/">→ الرئيسية</a>'
    body = f'      <div class="topics">\n{cards}\n      </div>'
    return _shell(BOOK_TITLE, f'{H.escape(AUTHOR)} — {ar(len(lessons))} درسًا', nav, body)


if __name__ == '__main__':
    if '--dry-run' in sys.argv:
        for i, (s, t) in enumerate(LESSONS, 1):
            end = LESSONS[i][0] if i < len(LESSONS) else END_LAST
            verses = extract_verses(s, end)
            print(f'[{i:2d}] {t[:40]:<40} | {len(verses)} vers')
        sys.exit(0)

    for f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(f).unlink()
    for i, (s, t) in enumerate(LESSONS):
        end = LESSONS[i + 1][0] if i + 1 < len(LESSONS) else END_LAST
        prev = i if i > 0 else None
        nxt = i + 2 if i + 1 < len(LESSONS) else None
        (OUT / f'{i+1}.html').write_text(lesson_page(i, t, s, end, prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(index_page(LESSONS), encoding='utf-8')
    print(f'{len(LESSONS)} leçons écrites dans {OUT}')
