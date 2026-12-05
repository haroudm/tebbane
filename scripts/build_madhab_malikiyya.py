#!/usr/bin/env python3
"""Génère la leçon « تحرير مذهب السادة المالكية في ترك العمل يوم الجمعة »
(source : souhnoun.com — texte pris tel quel, sans modification)."""
import html as H
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'tark-al-amal-yawm-al-jumua.html'

TITLE = 'تحرير مذهب السادة المالكية في ترك العمل يوم الجمعة'
SUBTITLE = 'دروس عامة — مذهب السادة المالكية'

# Texte intégral de l'article, pris tel quel.
PARAGRAPHS = [
    'ذهب السادة المالكية إلى كراهة ترك العمل يوم الجمعة إذا كان تركه تعبدا وتعظيما لما فيه من التشبه باليهود والنصارى في سبتهم وأحدهم.',
    'قال الشيخ خليل في المختصر (و كره ترك العمل يومها) (أي الجمعة).',
    'قال الحطاب (أي يكره ترك العمل يوم الجمعة يريد إذا تركه تعظيما لليوم كما يفعل أهل الكتاب) (1) وأصل القول رواية في العتبية عن الإمام.',
    'قال الحافظ الباجي في شرح الموطأ (وروى أشهب عن مالك في العتبية أن أصحاب رسول الله صلى الله عليه وسلم كانوا يكرهون ترك العمل يوم الجمعة على نحو تعظيم اليهود للسبت والنصارى للأحد) انتهى (2).',
    'قال القاضي ابن رشد رحمه الله (وهذا لما روي أن النبي صلى الله عليه وسلم كان يأمر بمخالفة أهل الكتاب) (3).',
    'أما ترك العمل فيها للاستراحة فجائز وتركها للاشتغال بتحصيل مندوباتها كالغسل وإعداد ثوب لها أو سعي إليها وتبكير لها مندوب.',
    'قال في المواهب (وأما ترك العمل للاستراحة فمباح قال صاحب الطراز وتركه للاشتغال بأمر الجمعة من دخول حمام وتنظيف ثياب وسعي إلى مسجد من بعد منزل فحسن يثاب عليه انتهى) (4).',
    'قال الإمام الدسوقي في حاشيته على الشرح الكبير (قوله (وجاز للاستراحة) أي ما لم يترتب عليه ضياع عياله وإلا حرم) (5).',
    'فالخلاصة أن ترك العمل يوم الجمعة تعظيما كما يفعل أهل الكتاب مكروه وتركه لتحصيل مندوباتها والتهيئ لها مستحب وتركه للاستراحة جائز ما لم يؤد إلى ضياع عياله وأهل بيته فيحرم.',
    'والله أعلم',
]

NOTES = [
    '(1) مواهب الجليل للحطاب (177/2)',
    '(2) المنتقى شرح الموطأ للباجي (185/1)',
    '(3) البيان و التحصيل لابن رشد (296/1)',
    '(4) مواهب الجليل (177/2)',
    '(5) حاشية الدسوقي عل الشرح الكبير (613/1)',
]

CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52;
        --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%,#f3ead5 0%,var(--cream) 46%);
        color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2.1; }
      .frame { max-width:780px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; align-items:center; gap:.75rem; flex-wrap:wrap;
        padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color:var(--gold); }
      header { text-align:center; margin-bottom:1.6rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 .2rem; font-size:clamp(1.4rem,4vw,1.9rem); font-weight:700; color:var(--green-dark); line-height:1.6; }
      .subtitle { margin:.2rem 0 0; color:#7a6f58; font-size:.95rem; }
      article { font-size:1.1rem; text-align:justify; }
      article p { margin:.6rem 0; }
      .notes { margin-top:1.6rem; padding-top:.9rem; border-top:1px dashed var(--border); font-size:.9rem; color:#6b6250; }
      .notes div { margin:.25rem 0; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""


def build():
    body = '\n'.join(f'<p>{H.escape(p)}</p>' for p in PARAGRAPHS)
    notes_html = '\n'.join(f'<div>{H.escape(n)}</div>' for n in NOTES)
    html = f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(TITLE)} — موقع الشيخ العربي التبّان</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}
    </style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
        <a href="/dourous/">→ دروس</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:72px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(TITLE)}</h1>
        <p class="subtitle">{H.escape(SUBTITLE)}</p>
      </header>
      <article>
{body}
      </article>
      <div class="notes">
{notes_html}
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''
    OUT.write_text(html, encoding='utf-8')
    print(f'→ {OUT.name}')


if __name__ == '__main__':
    build()
