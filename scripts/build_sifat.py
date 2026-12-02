#!/usr/bin/env python3
"""Génère les leçons de « صفات الحروف » (منظومة القواعد التجويدية) — une leçon par بيت."""
import re
import html as H
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'tajweed' / 'sifat-al-huruf'
OUT.mkdir(parents=True, exist_ok=True)

SHEIKH = 'الشيخ البيسوسي'
TITLE = 'صفات الحروف'

# ─── أبيات المنظومة ───────────────────────────────────────────────────────
VERSES = [
    "يَقُولُ رَاجِي عَفْوِ رَبٍّ سَامِعِ • مُحَمَّدُ بْنُ الْجَزَرِيِّ الشَّافِعِي",
    "وَالْحَمْدُ لِلَّهِ الَّذِي وَفَّقَنَا • لِاتِّبَاعِ سُنَّةِ الْمُصْطَفَى",
    "صَلَّى عَلَيْهِ وَرَبُّنَا أَبَدًا • مَا نَاحَ فِي الْأَيْكِ حَمَامٌ وَغَرَّدَا",
    "وَالْأَخْذُ بِالتَّجْوِيدِ حَتْمٌ لَازِمُ • مَنْ لَمْ يُجَوِّدِ الْقُرْآنَ آثِمُ",
    "لِأَنَّهُ بِهِ الْإِلَهُ أَنْزَلَا • وَهَكَذَا مِنْهُ إِلَيْنَا وَصَلَا",
    "وَهُوَ أَيْضًا حِلْيَةُ التِّلَاوَةِ • وَزِينَةُ الْأَدَاءِ وَالْقِرَاءَةِ",
    "وَبَعْدُ إِنَّ الْحَرْفَ وَالْأَصْفَاتِ • مَجْهُورُهَا وَالْهَمْسُ الْحَرْفُ فَاعْلَمْ بِهِ",
    "الْهَمْسُ فَحَوَى الْحُرُوفَ الْعَشَرَةَ • الْهَمْسُ فَحَوَى الْحُرُوفَ الْعَشَرَةَ",
    "لِلْجَهْرِ ... • الْجَهْرُ ...",
    "لِلشِّدَّةِ ... • الشِّدَّةُ ...",
    "لِلرَّخَاوَةِ ... • الرَّخَاوَةُ ...",
    "لِلِاسْتِعْلَاءِ ... • الِاسْتِعْلَاءُ ...",
    "لِلِاسْتِفَالِ ... • الِاسْتِفَالُ ...",
    "لِلْإِطْبَاقِ ... • الْإِطْبَاقُ ...",
    "لِلِانْفِتَاحِ ... • الِانْفِتَاحُ ...",
    "السِّين يُخَصُّ صِفَتَيْنِ سُفْلَى • هَمْسٌ صِفَتُهَا فَاحْفَظْ وَالِاسْتِفَالُ",
    "الشِّين أَنَّهُ مَوْصُوفٌ بِصِفَةٍ سُفْلَى • صَحَّ هَمْسُهَا وَرَخَاوَةٌ وَالِاسْتِفَالُ",
    "الصَّاد الِاسْتِعْلَاءُ وَالْهَمْسُ مُطْبَقَةٌ • صَفِيرُهَا وَالْإِصْمَاتُ لَهَا",
    "الضَّاد جَهْرٌ وَرِخْوٌ مَعَ اسْتِعْلَائِهِ • إِطْبَاقُهُ وَالِاسْتِطَالَةُ",
    "الطَّاء جَهْرٌ وَشِدَّةٌ وَأَصْمَتَتْ • فَلَقْلَةٌ عُلُوٌّ كَذَا وَالْأَطْبَقَتْ",
    "الظَّاء صَحَّ مَعَ إِطْبَاقِهِ • عُلُوٌّ وَجَهْرٌ وَرِخْوٌ وَأَصْمَتَتْ",
    "الْعَيْن جَهْرٌ وَتَوَسُّطٌ مُحَصَّلًا • فَاسْتِعْلَاءٌ مَعَ انْفِتَاحِ",
    "الْغَيْن الِاسْتِعْلَاءُ مَعَ انْفِتَاحِ • وَرِخْوُهُ كَذَا الْجَهْرُ وَأَصْمَتَتْ",
    "الْفَاء فَحَقَّ اسْتِفَالُ الْفَاءِ دَوْمًا • وَهِمْسُهُ وَرَخَاوَةٌ وَالْإِصْمَاتُ",
    "الْقَاف جَهْرٌ وَشِدَّةٌ وَقَلْقَلَةٌ • وَالِانْفِتَاحُ وَالِاسْتِعْلَاءُ",
    "الْكَاف صَحَّتْ شِدَّةٌ هَمْسٌ • وَالِانْفِتَاحُ الِاسْتِفَالُ كَافِي",
    "اللَّام الِاسْتِفَالُ مَعْ وَسْطٍ فَنَحْ • جَهْرُ وَالِانْحِرَافُ وَالذَّلْقُ نَحْ",
    "الْمِيم الِاسْتِفَالُ مَعْ وَسْطٍ فَنَحْ • الْغُنَّةُ مَعْ وَسْطٍ فَنَحْ",
    "النُّون الِاسْتِفَالُ مَعْ وَسْطٍ فَنَحْ • الْغُنَّةُ مَعْ وَسْطٍ فَنَحْ",
    "الْهَاء الِاسْتِفَالُ مَعَ فَتْحٍ كَذَا • هَمْسٌ وَرِخْوٌ ثَابِتَانِ خُذَا",
    "لِلْأَوَامِرِ رَفْعُ إِضْمَامِ سُفْلِ • فَتْحُ وَرَخْوُ شَمْلُهُ لَقَدْ حَصَلَ",
    "لَنَا بِالِاسْتِفَالِ عَنْ فَتْحٍ كَذَا • جَهْرُهُ وَرَخْوٌ لَنَا أَضْمَامُهُ مَدَا",
    "وَلِحَرْفِ الْمَدِّ لَهُ اشْتَرَكَ • فِي نَخْسِ سُرْفَاصِ لَهُ إِدْغَامُهُ",
    "رَضَاوَةٌ جَهْرُهُ وَفَتْحُهُ كَذَا • إِصْمَاتٌ كُلٌّ وَاسْتِفَالُ الشِّدَّةِ",
    "ثُمَّ الصَّلَاةُ وَالسَّلَامُ أَبَدًا • لِلْمُصْطَفَى وَآلِهِ ذَوِي الْهُدَى",
]

# ─── sections (أبواب) : (titre, début, fin exclusif) ───────────────────────
SECTIONS = [
    ("المقدمة", 0, 8),
    ("الصفات", 8, 15),
    ("صفات الحروف", 15, 34),
    ("الخاتمة", 34, 35),
]

lessons = []
for i, v in enumerate(VERSES):
    bab = next((t for t, s, e in SECTIONS if s <= i < e), '')
    lessons.append({'num': i + 1, 'verse': v, 'bab': bab})


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52; --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%, #f3ead5 0%, var(--cream) 46%); color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2.1; overflow-x:hidden; }
      .frame { max-width:780px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; align-items:center; gap:.75rem; padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color:var(--gold); }
      header { text-align:center; margin-bottom:1.6rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.9; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap; padding:.6rem .8rem; margin-bottom:1rem; border:1px solid #e5e0d4; border-radius:10px; background:#fff; }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none; background:var(--green); color:#fff; border-radius:8px; }
      .vnav a.disabled { opacity:.4; pointer-events:none; }
      article { font-size:1.08rem; text-align:justify; }
      .matn { margin:1rem 0; padding:1.2rem 1.2rem; background:#eef3fd; border:1px solid #c6d5f0; border-radius:10px; font-weight:600; color:#1d4ed8; font-size:1.3rem; text-align:center; line-height:2.1; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold); }
      .topics { display:grid; grid-template-columns:1fr; gap:.5rem; }
      .card { display:flex; gap:.7rem; align-items:center; background:var(--card); border:1px solid var(--border); border-radius:12px; padding:.6rem .9rem; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .dot { flex:0 0 auto; width:1.8rem; height:1.8rem; display:flex; align-items:center; justify-content:center; border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; }
      .card .label { font-weight:600; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""


def lesson_page(d, prev, nxt):
    prev_html = f'<a href="{prev["num"]}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_html = f'<a href="{nxt["num"]}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>البيت {ar(d["num"])} — {TITLE} — {SHEIKH}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  </head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
        <a href="/tajweed">↑ التجويد</a>
      </nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(d["verse"])}</h1>
        <p class="sub">{H.escape(d["bab"])} — {SHEIKH}</p>
      </header>
      <div class="vnav">{prev_html}<a href="/tajweed/sifat-al-huruf/">↑ صفات الحروف</a>{next_html}</div>
      <article>
        <div class="matn">{H.escape(d["verse"])}</div>
      </article>
      <div class="vnav" style="position:static;">{prev_html}<a href="/tajweed/sifat-al-huruf/">↑ صفات الحروف</a>{next_html}</div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def category_page(all_lessons):
    groups = []
    for d in all_lessons:
        if not groups or groups[-1][0] != d['bab']:
            groups.append([d['bab'], [d]])
        else:
            groups[-1][1].append(d)
    parts = []
    for bab, lst in groups:
        cards = '\n'.join(
            f'<a class="card" href="{x["num"]}.html"><span class="dot">{ar(x["num"])}</span>'
            f'<span class="label">{H.escape(x["verse"])}</span></a>'
            for x in lst)
        parts.append(f'<div class="section-title">{H.escape(bab)} ({len(lst)})</div>\n<div class="topics">\n{cards}\n</div>')
    body = '\n'.join(parts)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{TITLE} — {SHEIKH}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  </head>
  <body>
    <div class="frame">
      <nav class="top"><a href="/">→ الرئيسية</a><a href="/tajweed">↑ التجويد</a></nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{TITLE}</h1>
        <p class="sub">منظومة في صفات الحروف — {SHEIKH}</p>
      </header>
      {body}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


import glob as _glob
for _f in _glob.glob(str(OUT / '[0-9]*.html')):
    Path(_f).unlink()
for i, d in enumerate(lessons):
    prev = lessons[i - 1] if i > 0 else None
    nxt = lessons[i + 1] if i < len(lessons) - 1 else None
    (OUT / f'{d["num"]}.html').write_text(lesson_page(d, prev, nxt), encoding='utf-8')
(OUT / 'index.html').write_text(category_page(lessons), encoding='utf-8')
print(f'{len(lessons)} leçons écrites dans {OUT}')
