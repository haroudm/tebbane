#!/usr/bin/env python3
"""Génère la catégorie « دروس العقيدة الطحاوية » (32 leçons) à partir du texte
de « الدرة البهية في حل ألفاظ العقيدة الطحاوية » (شرح الشيخ بن يوسف — الدروس الشيخ غانم)."""
import re
import html as H
from pathlib import Path

SRC = Path('/media/malek/DONNEES/pydev/ocr/data_out/الدرة البهية-texte.txt')
OUT = Path('/media/malek/DONNEES/pydev/tebbane/tahawiyya')
OUT.mkdir(parents=True, exist_ok=True)

TITLES = {
    1: 'مقدمة — أهمية العقيدة وشمولها',
    2: '﴿ولا شيء مثله﴾ — التوحيد والتنزيه',
    3: 'علم الكلام عند أهل الحق',
    4: '﴿ولا يكون إلا ما يريد﴾ — المشيئة',
    5: '﴿ما زال بصفاته قديمًا قبل خلقه﴾',
    6: '﴿ليس بعد خلق الخلق استفاد اسم الخالق﴾',
    7: '﴿وأمرهم بطاعته ونهاهم عن معصيته﴾',
    8: '﴿لا رادّ لقضائه﴾ — القضاء والقدر',
    9: '﴿القرآن كلام الله منه بدا بلا كيفية﴾',
    10: '﴿الرؤية حق لأهل الجنة بغير إحاطة﴾',
    11: 'ردّ تأويل أهل السنة لآيات الصفات',
    12: 'الإيمان بالرؤية',
    13: '﴿المعراج حق﴾',
    14: '﴿وقد علم الله فيما لم يزل عدد من يدخل الجنة﴾',
    15: '﴿العلم علمان﴾ — علم الله الأزلي',
    16: '﴿فلو اجتمع الخلق كلهم﴾ — الكتابة في اللوح',
    17: '﴿العرش والكرسي حق﴾',
    18: '﴿محيط بكل شيء﴾ — إحاطة العلم',
    19: '﴿نؤمن بالملائكة والنبيين والكتب﴾',
    20: '﴿نسمّي أهل قبلتنا مؤمنين مسلمين﴾',
    21: '﴿ولا نجادل في القرآن﴾',
    22: '﴿ونستغفر لمسيئهم ونخاف عليهم﴾',
    23: '﴿والمؤمنون كلهم أولياء الرحمن﴾',
    24: '﴿ونرى الصلاة خلف كل برّ وفاجر﴾',
    25: '﴿ونتبع السنة والجماعة﴾',
    26: '﴿ونؤمن بالكرام الكاتبين﴾',
    27: '﴿ونؤمن بالبعث وجزاء الأعمال﴾',
    28: '﴿والجنة والنار مخلوقتان لا تفنيان﴾',
    29: '﴿والخير والشر مقدّران﴾',
    30: '﴿وفي دعاء الأحياء وصدقاتهم منفعة للأموات﴾',
    31: '﴿وبغضهم كفر ونفاق وطغيان﴾ — حب الصحابة',
    32: '﴿ومن أحسن القول في أصحاب رسول الله﴾',
}

ORDINALS = {
    1: 'الأول', 2: 'الثاني', 3: 'الثالث', 4: 'الرابع', 5: 'الخامس', 6: 'السادس',
    7: 'السابع', 8: 'الثامن', 9: 'التاسع', 10: 'العاشر', 11: 'الحادي عشر',
    12: 'الثاني عشر', 13: 'الثالث عشر', 14: 'الرابع عشر', 15: 'الخامس عشر',
    16: 'السادس عشر', 17: 'السابع عشر', 18: 'الثامن عشر', 19: 'التاسع عشر',
    20: 'العشرون', 21: 'الحادي والعشرون', 22: 'الثاني والعشرون', 23: 'الثالث والعشرون',
    24: 'الرابع والعشرون', 25: 'الخامس والعشرون', 26: 'السادس والعشرون',
    27: 'السابع والعشرون', 28: 'الثامن والعشرون', 29: 'التاسع والعشرون',
    30: 'الثلاثون', 31: 'الحادي والثلاثون', 32: 'الثاني والثلاثون',
}

# ─── Lecture et découpe ────────────────────────────────────────────────────
lines = SRC.read_text(encoding='utf-8').splitlines()

starts = []
for i, ln in enumerate(lines):
    m = re.match(r'^الدرس (.+)$', ln.strip())
    if m:
        name = m.group(1).strip().rstrip('0123456789* ')
        starts.append((i, name))

lessons = []
for idx, (pos, name) in enumerate(starts):
    end = starts[idx + 1][0] if idx + 1 < len(starts) else len(lines)
    num = idx + 1
    # contenu : lignes après l'en-tête de leçon
    body = []
    for ln in lines[pos + 1:end]:
        s = ln.strip()
        if s:
            body.append(s)
    lessons.append({'num': num, 'title': TITLES.get(num, name), 'body': body})

# ─── Conversion en HTML ────────────────────────────────────────────────────
def body_to_html(body):
    paras = []
    for p in body:
        # mettre en gras la citation du متن (قال المؤلف ...)
        p2 = H.escape(p)
        p2 = re.sub(r'(قال المؤلف رحمه الله\s*\([^)]*\))', r'<b>\1</b>', p2)
        paras.append(f'<p>{p2}</p>')
    return '\n'.join(paras)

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
      h1 { margin:.6rem 0 0; font-size:clamp(1.4rem,4vw,1.9rem); font-weight:700; color:var(--green-dark); line-height:1.7; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap;
        padding:.6rem .8rem; margin-bottom:1.2rem; border:1px solid var(--border); border-radius:10px;
        background:var(--card); position:sticky; top:0; z-index:10; }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none;
        background:var(--green); color:#fff; border-radius:8px; }
      .vnav a:hover { background:var(--green-dark); }
      .vnav a.disabled { background:#c9c0a8; pointer-events:none; }
      .vnav select { font-family:inherit; font-size:1rem; padding:.3rem .5rem; border:1px solid #d8d2c4;
        border-radius:8px; background:#fff; max-width:11rem; }
      article { font-size:1.08rem; text-align:justify; }
      article p { margin:.5rem 0; }
      article b { color:var(--green-dark); }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold);
        display:flex; align-items:center; gap:.6rem; }
      .section-title::after { content:''; flex:1; height:1px; background:var(--border); }
      .topics { display:grid; gap:.8rem; }
      .card { display:flex; align-items:center; gap:.8rem; padding:.9rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; width:2rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.8rem; }
      .card .label { font-size:1rem; font-weight:600; }
      .card .sub { display:block; font-size:.8rem; font-weight:400; color:#7a6f58; }
"""

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def lesson_page(d, prev, nxt, all_lessons):
    opts = '\n'.join(f'<option value="{x["num"]}">الدرس {ORDINALS[x["num"]]}</option>' for x in all_lessons)
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>الدرس {ORDINALS[d["num"]]} — {d["title"]} — موقع الشيخ العربي التبّان</title>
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
        <a href="./">↑ العقيدة الطحاوية</a>
      </nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(d["title"])}</h1>
        <p class="sub">الدرس {ORDINALS[d["num"]]}</p>
      </header>
      <div class="vnav">
        {prev_html}
        <select onchange="if(this.value)location.href=this.value+'.html';">
          <option value="{d['num']}" selected>الدرس {ORDINALS[d['num']]}</option>
{opts}
        </select>
        {next_html}
      </div>
      <article>
{body_to_html(d["body"])}
      </article>
      <div class="vnav" style="position:static;">
        {prev_html}
        <a href="./">↑ العقيدة الطحاوية</a>
        {next_html}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''

def category_page(all_lessons):
    cards = '\n'.join(
        f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
        f'<span class="label">{H.escape(x["title"])}<span class="sub">الدرس {ORDINALS[x["num"]]}</span></span></a>'
        for x in all_lessons)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>دروس العقيدة الطحاوية — موقع الشيخ العربي التبّان رحمه الله</title>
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
        <h1>دروس العقيدة الطحاوية</h1>
        <p class="sub">شرح الشيخ بن يوسف — الدروس: الشيخ غانم</p>
      </header>
      <div class="section-title">الدروس ({len(all_lessons)})</div>
      <div class="topics">
{cards}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''

# ─── Écriture ──────────────────────────────────────────────────────────────
for i, d in enumerate(lessons):
    prev = lessons[i - 1] if i > 0 else None
    nxt = lessons[i + 1] if i < len(lessons) - 1 else None
    (OUT / f"{d['num']}.html").write_text(lesson_page(d, prev, nxt, lessons), encoding='utf-8')
(OUT / 'index.html').write_text(category_page(lessons), encoding='utf-8')
print(f'{len(lessons)} leçons écrites dans {OUT}')
