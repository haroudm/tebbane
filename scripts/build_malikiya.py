#!/usr/bin/env python3
"""Génère « أقوال السادة المالكية في تنزيه رب البرية عن الجهة والمكان والجسمية »
(catégorie العقيدة) — une leçon par savant : auteur = le savant, matn = citation,
sharh = notes de bas de page / commentaire."""
import re
import html as H
import json
import sys
import glob as _glob
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/أقوال السّادة المالكية في تنزيه ربّ البريّة_ocr_deepseek.md')
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'aqwal-al-malikiyya'
OUT.mkdir(parents=True, exist_ok=True)

BOOK_TITLE = 'أقوال السادة المالكية في تنزيه رب البرية عن الجهة والمكان والجسمية'
CATEGORY = 'العقيدة'
CATEGORY_URL = '/aqeedah'
BOOK_URL = '/aqwal-al-malikiyya/'

DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)


lines = SRC.read_text(encoding='utf-8').splitlines()
if lines and lines[0].startswith('\ufeff'):
    lines[0] = lines[0][1:]

RUN = 'أقوال السادة المالكية'


def norm_run(s):
    s = s.replace('**', '').strip()
    return RUN in s


# ─── sections : (ligne de départ 1-indexée, titre propre) ─────────────────
SECTIONS = [
    (744, 'التمهيد'),
    (803, 'سير أعلام النبلاء'),
    (863, 'حياة الأنبياء وطبقات الأصفياء'),
    (915, 'الرسالة القدسية'),
    (977, 'بغية المسترشدين'),
    (1034, 'إتحاف المريد بجوهرة التوحيد'),
    (1082, 'المقدمات الممهدات'),
    (1190, 'البراهين الجلية'),
    (1254, 'شرح عقيدة الإمام مالك الصغير'),
    (1309, 'الأنوار السنية'),
    (1410, 'الانحياز عن الجبر والاحتياز'),
    (1492, 'الإمام ابن عرفة'),
    (1551, 'جوهرة التوحيد'),
    (1691, 'تفسير الإمام ابن عرفة'),
    (1739, 'جوهرة التوحيد'),
    (1806, 'تنزيه رب البرية'),
    (1864, 'تفسير الثعالبي'),
    (1914, 'المحرر الوجيز'),
    (1972, 'البراهين الجلية في تنزيه رب البرية'),
    (2018, 'مقدمة ابن خلدون'),
    (2089, 'فتاوى البرزلي'),
    (2194, 'تنزيه رب البرية عن الجهة والمكان والجسمية'),
    (2237, 'تنزيه المالكية عن الجهة والمكان والجسمية'),
    (2286, 'البرهان المؤيد'),
    (2328, 'البحر المورود'),
    (2378, 'الأصل الجامع في إيضاح الدرر المنظومة'),
    (2536, 'طلع البشرى على العقيدة الصغرى'),
    (2644, 'نصرة الإمام الأخضري'),
    (2738, 'المعيار المعرب'),
    (2816, 'فتح الباري'),
    (2900, 'شرح العقيدة الصغرى'),
    (2953, 'العقائد الإسلامية'),
    (3069, 'الانتصار في مسائل الخلاف'),
    (3136, 'كشف الستار في أصول الدين'),
    (3327, 'شرح على متن الرسالة'),
    (3448, 'المنهج'),
    (3508, 'ابن القيم وموقفه من التأويل'),
    (3576, 'الإنكار على من أشرك بالله'),
    (3662, 'مقالات وفوائد'),
    (3709, 'مقالات وفوائد'),
    (3757, 'مباحث المالكية في تنزيه رب البرية'),
    (3801, 'معين المريد للسالكين'),
    (3867, 'العقيدة النورية'),
    (3946, 'الأنوار السنية في الأجوبة النجدية'),
    (4245, 'المنهج السديد في شرح كفاية المريد'),
    (4363, 'التمسك بالوغليسي'),
    (4430, 'البيان في شرح تحفة الطلاب'),
    (4478, 'شرح حديث النزول'),
    (4553, 'عارضة الأحوذي بشرح صحيح البخاري'),
    (4607, 'شرح الزرقاني على موطأ الإمام مالك'),
    (4665, 'الاعتقاد'),
    (4715, 'اللامع الصبيح في شرح أسماء الله الحسنى'),
    (4772, 'اللامع الصبيح بشرح الجامع الصحيح'),
    (4840, 'اللامع الصبيح'),
    (4947, 'اللامع الصبيح بشرح الجامع الصحيح'),
    (5043, 'اللآمع الأبهج'),
    (5122, 'شرح الزرقاني على موطأ الإمام مالك'),
    (5182, 'عقائد الفرق'),
    (5269, 'الإفادات والإنشادات'),
    (5365, 'شرح هرقلة'),
    (5527, 'منظومة عقيدة العوام'),
    (5586, 'المقدمة القرطبية'),
    (5705, 'بغية الطالب في شرح عقيدة ابن الحاجب'),
    (5764, 'الأجوبة الفاخرة'),
    (5959, 'حاشية الدسوقي على الشرح الكبير'),
    (6019, 'العقيدة البرهانية والفصول الإيمانية'),
    (6189, 'الرياض الخلافية'),
]

AUTHOR_OVERRIDE = {
    744: 'أبو عمر يوسف بن عبد الله بن محمد ابن عبد البر النمري الأندلسي (368 - 463 هـ)',
    803: 'شمس الدين محمد بن أحمد بن عثمان الذهبي (673 - 748 هـ)',
    863: 'الحافظ أبو نعيم أحمد بن عبد الله الأصبهاني (المتوفى سنة 430 هـ)',
    915: 'محيي الدين بن عربي',
    977: 'القاضي عياض بن موسى اليحصبي (476 - 544 هـ)',
    1034: 'عبد السلام بن إبراهيم اللقاني المالكي (ت 1078 هـ)',
    1082: 'أبو الوليد محمد بن أحمد بن رشد القرطبي (المتوفى 520 هـ)',
    1190: 'محمد بن أبي طالب الأنصاري (المتوفى 432 هـ)',
    1254: 'أبو الحسن علي بن عبد الله بن أبي بكر السمهودي (المتوفى 911 هـ)',
    1309: 'القاضي أبو بكر بن العربي المعافري (المتوفى 543 هـ)',
    1410: 'عبد الفتاح بن صالح قديش اليافعي',
    1492: 'أبو عبد الله محمد بن محمد بن عرفة الوارغي (المتوفى 803 هـ)',
    1551: 'إبراهيم الباجوري',
    1691: 'أبو عبد الله محمد بن محمد بن عرفة الورغمي (المتوفى 803 هـ)',
    1739: 'أبو عبد الله محمد بن محمد بن عرفة الرعيني (المتوفى 803 هـ)',
    1806: 'أبو عبد الله محمد بن يوسف السنوسي (المتوفى 895 هـ)',
    1864: 'عبد الرحمن بن محمد بن مخلوف أبو زيد الثعالبي (786 - 875 هـ)',
    1914: 'القاضي أبو محمد عبد الحق بن غالب بن عطية الأندلسي (المتوفى 542 هـ)',
    1972: 'أبو محمد عبد الله بن أبي زيد القيرواني (المتوفى 386 هـ)',
    2018: 'عبد الرحمن بن خلدون (732 - 808 هـ)',
    2089: 'أبو القاسم بن أحمد البلوي المعروف بالبرزلي (المتوفى 841 هـ)',
    2194: 'أبو العباس البسيلي التونسي (ت 830 هـ) ويذيله تكميل المهم لابن غازي العثماني المكناسي (ت 919 هـ)',
    2237: 'الإمام إبراهيم اللقاني (ت 1041 هـ)',
    2286: 'سيدي أحمد بن علي الرفاعي',
    2328: 'صالح بن محمد بن أحمد البلقيني الشافعي',
    2378: 'حسن بن الحاج عمر بن عبد الله السيواسي',
    2536: 'إبراهيم بن أحمد المارغني الزيتوني المالكي (ت 1349 هـ)',
    2644: 'الإمام الأخضري',
    2738: 'أبو العباس أحمد بن يحيى الونشريسي (المتوفى بفاس سنة 914 هـ)',
    2816: 'الحافظ أحمد بن علي بن حجر العسقلاني (773 - 852 هـ)',
    2900: 'أحمد الدردير — شرح إسماعيل بن موسى الحامدي المالكي',
    2953: 'أحمد بن محمد القادري الشهير بالدردير (المتوفى 1201 هـ)',
    3069: 'محمد بن محمد بن عرفة الورغي التونسي (المتوفى 803 هـ)',
    3136: 'علي بن محمد المنوفي المالكي الأزهري (857 - 939 هـ)',
    3327: 'أحمد بن محمد بن عيسى البرنسي المعروف بزروق (المتوفى 899 هـ) — مع قاسم بن عيسى بن ناجي',
    3448: 'محمد أحمد الداه الشنقيطي الموريتاني',
    3508: 'أحمد الخطيب الشهير بابن نقد القسطلاني (المتوفى 810 هـ)',
    3576: 'محمد زاهد الكوثري',
    3662: 'يوسف الصديقي',
    3709: 'محمد علي الصابوني',
    3757: 'محمد علي الظاهر الزيتاني',
    3801: 'أبو الحسن علي النوري الصفاقسي (1053 - 1118 هـ)',
    3867: 'أبو الحسن علي النوري الصفاقسي',
    3946: 'محمد بن أحمد بن محمد المالكي الطيب ببارة',
    4245: 'أبو عبد الله محمد بن يوسف السنوسي (المتوفى 899 هـ)',
    4363: 'عبد الرحمن بن أحمد الوغليسي البجائي الجزائري (ت 786 هـ)',
    4430: 'محمد التاويل',
    4478: 'ابن بطان',
    4553: 'الحافظ ابن العربي المالكي (435 - 463 هـ)',
    4607: 'محمد بن عبد الباقي الزرقاني المالكي',
    4665: 'أبو عبد الله محمد بن محمد بن محمد العبدري المالكي الفاسي (المتوفى 737 هـ)',
    4715: 'أبو عبد الله محمد بن أحمد بن أبي بكر التلمساني (ت 671 هـ)',
    4772: 'أبو عبد الله محمد بن أحمد بن أبي بكر القرشي (ت 716 هـ)',
    4840: 'أبو عبد الله محمد بن أحمد بن أبي بكر القرطبي (ت 671 هـ)',
    4947: 'أبو عبد الله محمد بن أحمد بن أبي بكر المقرئ (ت 761 هـ)',
    5043: 'أبو عبد الله محمد بن أحمد بن أبي بكر الفرموي (ت 671 هـ)',
    5122: 'محمد بن عبد الباقي الزرقاني',
    5182: 'سلامة القضاعي',
    5269: 'أبو إسحاق إبراهيم بن موسى الشاطبي (المتوفى 790 هـ)',
    5365: 'أبو بكر محمد بن الحسن بن فورك الأنصاري',
    5527: 'أحمد المرزوقي المالكي',
    5586: 'يحيى القرطبي (486 - 567 هـ) بشرح أحمد بن زروق البرنسي',
    5705: 'أحمد بن محمد بن زكري التلمساني (المتوفى 900 هـ)',
    5764: 'شهاب الدين أحمد بن إدريس الصنهاجي المشهور بالقرافي (626 - 684 هـ)',
    5959: 'سيدي أحمد الدردير',
    6019: 'أبو عمرو عثمان السلاجي (521 - 594 هـ)',
    6189: 'علي بن خليفة المساكني الحسني (1080 - 1172 هـ)',
}


def is_run_header(s):
    return norm_run(s)


PAGE_NOISE = re.compile(r'^[0-9٠-٩]{1,4}\.?$')
DASHED_PAGE = re.compile(r'^[-–—]?\s*[0-9٠-٩]{1,4}\s*[-–—]?$')
HEADING_LINE = re.compile(r'^#{1,4}\s')
FOOTNOTE = re.compile(r'^\([0-9٠-٩]{1,4}\)')
SEP = {'---', '***', '___', '__', '```', '```markdown', '------', '--------', '----', '-----', 'ــــــ', '........'}


def extract_section(start_line, end_line):
    """start_line, end_line : 1-indexés. Retourne (matn_paras, sharh_paras)."""
    body = lines[start_line:end_line - 1]
    title_end = None
    for i, ln in enumerate(body):
        if is_run_header(ln):
            title_end = i
            break
    content = body[title_end + 1:] if title_end is not None else body

    matn_lines = []
    sharh_blocks = []
    cur_foot = None
    in_foot = False
    for ln in content:
        s = ln.strip()
        if not s:
            continue
        if s in SEP:
            continue
        if is_run_header(s):
            continue
        if PAGE_NOISE.match(s) or DASHED_PAGE.match(s):
            continue
        if HEADING_LINE.match(s):
            continue
        if FOOTNOTE.match(s):
            if matn_lines:
                if cur_foot:
                    sharh_blocks.append(cur_foot)
                cur_foot = [s]
                in_foot = True
            continue
        if in_foot and cur_foot is not None:
            cur_foot.append(s)
            continue
        matn_lines.append(s)

    if cur_foot:
        sharh_blocks.append(cur_foot)

    matn_text = '\n'.join(matn_lines)
    matn_text = re.sub(r'\(\d+\)', '', matn_text)
    matn_text = re.sub(r'\([٠-٩]+\)', '', matn_text)
    matn_text = matn_text.replace('</div>', '').replace('<div>', '')
    matn_paras = [re.sub(r'\s+', ' ', p).strip() for p in matn_text.split('\n') if p.strip()]
    matn_paras = [p for p in matn_paras if re.search(r'[\u0621-\u064a]', p)]

    sharh_paras = [' '.join(b).strip() for b in sharh_blocks]
    sharh_paras = [re.sub(r'\s+', ' ', p).strip() for p in sharh_paras if p.strip()]

    return matn_paras, sharh_paras


def build_manifest():
    sections = []
    starts = [s[0] for s in SECTIONS]
    for i, (start, title) in enumerate(SECTIONS):
        end = starts[i + 1] if i + 1 < len(starts) else len(lines) + 1
        author = AUTHOR_OVERRIDE.get(start, '')
        matn, sharh = extract_section(start, end)
        sections.append({
            'start': start, 'title': title, 'author': author,
            'matn': matn, 'sharh': sharh,
            'matn_len': sum(len(p) for p in matn), 'sharh_n': len(sharh),
        })
    return sections


def clean_matn(s):
    s = re.sub(r'<[^>]*>', ' ', s)          # balises HTML (mark, br, div...)
    s = s.replace('>>', ' ').replace('<<', ' ')
    s = s.replace('>', ' ').replace('<', ' ')
    s = s.replace('**', '').replace('*', '')
    s = re.sub(r'﴿[0-9٠-٩]+﴾', ' ', s)     # numéros de vers / lignes
    s = re.sub(r'[\[\]«»﴿﴾]', ' ', s)
    s = strip_tashkeel(s)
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
      nav.top { display:flex; justify-content:space-between; gap:.75rem; padding-bottom:.8rem;
        border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color:var(--gold); }
      header { text-align:center; margin-bottom:1.4rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.7; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .sub .author { color:var(--gold); font-weight:600; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap;
        padding:.6rem .8rem; margin-bottom:1.2rem; border:1px solid var(--border); border-radius:10px;
        background:var(--card); position:sticky; top:0; z-index:10; }
      .vnav a { font-family:inherit; font-size:.95rem; padding:.3rem .9rem; text-decoration:none;
        background:var(--green); color:#fff; border-radius:8px; }
      .vnav a:hover { background:var(--green-dark); }
      .vnav a.disabled { background:#c9c0a8; pointer-events:none; }
      article { font-size:1.08rem; text-align:justify; }
      article p { margin:.5rem 0; }
      .matn { margin:1rem 0; padding:1rem 1.2rem; background:#f4eedd; border:1px solid var(--border);
        border-radius:10px; font-weight:700; color:var(--green-dark); text-align:center; font-size:1.12rem; line-height:2.1; }
      .sharh-title { margin:1.6rem 0 .6rem; font-size:1.05rem; font-weight:600; color:var(--gold);
        display:flex; align-items:center; gap:.6rem; }
      .sharh-title::after { content:''; flex:1; height:1px; background:var(--border); }
      .sharh p { color:#55503f; font-size:1rem; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .topics { display:grid; gap:.8rem; }
      .card { display:flex; align-items:center; gap:.8rem; padding:.9rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; min-width:2.3rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; padding:0 .4rem; }
      .card .label { font-size:1rem; font-weight:600; }
      .card .sub2 { display:block; font-size:.82rem; font-weight:400; color:#7a6f58; }
"""


def _shell(title, sub_html, nav_html, body_html):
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
      <nav class="top">
        {nav_html}
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:72px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(title)}</h1>
        <p class="sub">{sub_html}</p>
      </header>
{body_html}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def lesson_page(d, prev, nxt):
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="{CATEGORY_URL}">↑ {H.escape(CATEGORY)}</a>')
    matn_text = clean_matn(' '.join(d['matn']))
    matn = f'<div class="matn">{H.escape(matn_text)}</div>'
    sharh_html = ''
    if d['sharh']:
        paras = '\n'.join(f'<p>{H.escape(p)}</p>' for p in d['sharh'])
        sharh_html = f'<div class="sharh-title">الحواشي والتوضيح</div><div class="sharh">\n{paras}\n</div>'
    vnav = f'''      <div class="vnav">
        {prev_html}
        <a href="{BOOK_URL}">↑ {H.escape(BOOK_TITLE)}</a>
        {next_html}
      </div>'''
    article = f'''      <article>
{matn}
{sharh_html}
      </article>'''
    sub_html = f'<span class="author">{H.escape(d["author"])}</span>'
    return _shell(d['title'], sub_html, nav, vnav + '\n' + article)


def book_page(all_lessons):
    cards = '\n'.join(
        f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
        f'<span class="label">{H.escape(x["title"])}<span class="sub2">{H.escape(x["author"])}</span></span></a>'
        for x in all_lessons)
    nav = (f'<a href="/">→ الرئيسية</a>'
           f'<a href="{CATEGORY_URL}">↑ {H.escape(CATEGORY)}</a>')
    body = f'      <div class="topics">\n{cards}\n      </div>'
    return _shell(BOOK_TITLE, f'{ar(len(all_lessons))} قولًا لعلماء المالكية', nav, body)


if __name__ == '__main__':
    dry = '--dry-run' in sys.argv
    sections = build_manifest()
    print(f'{len(sections)} sections')
    for i, s in enumerate(sections):
        flag = '' if (s['matn_len'] > 40 and s['author']) else '  <-- VÉRIFIER'
        print(f"[{i+1:2d}] {s['title'][:44]:<44} | matn={s['matn_len']:>4}c | sharh={s['sharh_n']:>2d} | {s['author'][:44]}{flag}")
    if dry:
        json.dump([{k: v for k, v in s.items() if k != 'matn'} for s in sections],
                  Path('/tmp/manifest.json').open('w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('\n(dry-run : manifest JSON dans /tmp/manifest.json)')
        sys.exit(0)

    for _f in _glob.glob(str(OUT / '[0-9]*.html')):
        Path(_f).unlink()
    for i, d in enumerate(sections):
        d['num'] = i + 1
    for i, d in enumerate(sections):
        prev = sections[i - 1] if i > 0 else None
        nxt = sections[i + 1] if i < len(sections) - 1 else None
        (OUT / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(book_page(sections), encoding='utf-8')
    print(f'{len(sections)} leçons écrites dans {OUT}')
