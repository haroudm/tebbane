#!/usr/bin/env python3
"""Génère les leçons de « الاعتقاد والهداية إلى سبيل الرشاد » (الحافظ البيهقي).

Traitement incrémental : on ajoute des entrées à LESSONS (titre, ligne début,
ligne fin 1-indexée INCLUSIVE) puis on relance. L'état d'avancement est
sauvegardé dans scripts/itiqad_progress.json (prochaine ligne à traiter + leçons
produites). Les numéros de page, en-têtes/pieds de page et les notes « الفقير »
sont retirés.
"""
import re
import json
import html as H
import glob
from pathlib import Path

# le nom du fichier OCR contient des codepoints composites (ا + ٕ) : on le localise par motif
_src_matches = glob.glob('/media/malek/DONNEES/pydev/ocr/data_out/*بيهقي*_ocr_deepseek.md')
if not _src_matches:
    raise SystemExit('fichier source البيهقي introuvable')
SRC = Path(_src_matches[0])
ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'itiqad'
OUT.mkdir(parents=True, exist_ok=True)
PROGRESS = ROOT / 'scripts' / 'itiqad_progress.json'

SHEIKH = 'الحافظ أبو بكر البيهقي رحمه الله'
BIO_URL = '/tarajim/27'
BIO_LABEL = 'ترجمة المؤلف'
TITLE = 'الاعتقاد والهداية إلى سبيل الرشاد'
CATEGORY_URL = '/aqeedah'
CATEGORY_LABEL = 'العقيدة'

# corrections OCR ponctuelles (appliquées au texte nettoyé)
CORRECTIONS = [
    ('وِقْرٌ (١) بغيرِ', 'وِقْرٌ (١) بعيرِ أي حمل ثقيل'),
    ('ويُورِكُ في عِلْمِهِ', 'وبورِك في عِلْمِهِ'),
    ('فَبَشِّرْهُ بِالْجَنَّةِ ﷺ', 'فَبَشِّرْهُ بِالْجَنَّةِ'),
    ('الْجَنَّةَ ﷺ', 'الْجَنَّةَ'),
    ('الْجَنَّةُ ﷺ', 'الْجَنَّةُ'),
    ('إِبْلِيسَ ﷺ', 'إِبْلِيسَ'),
    ('أَقَرَبُ أَجَلْهِمْ', 'أَقترَبُ أَجَلْهِمْ'),
]

# ─── leçons (titre, ligne début, ligne fin INCLUSIVE) ─────────────────────
LESSONS = [
    ('ترجمة الحافظ البيهقي رحمه الله', 66, 198),
    ('الباب الأول : أول ما يجب على العبد معرفته والإقرار به', 556, 659),
    ('الباب الثاني : الاستدلال على حدوث العالم (١)', 660, 706),
    ('الباب الثاني : الاستدلال على حدوث العالم (٢)', 707, 955),
    ('الباب الثاني : الاستدلال على حدوث العالم (٣)', 956, 1330),
    ('الباب الثالث : ذكر أسماء الله وصفاته', 1332, 1502),
    ('الباب الرابع : معاني الأسماء (١)', 1503, 1849),
    ('الباب الرابع : معاني الأسماء (٢)', 1850, 2137),
    ('الباب الخامس : بيان صفة الذات وصفة الفعل', 2139, 2500),
    ('الباب السادس : الآيات والأخبار في الصفات (١)', 2501, 2767),
    ('الباب السادس : الآيات والأخبار في الصفات (٢)', 2768, 3014),
    ('الباب السابع : صفة الفعل', 3015, 3157),
    ('الباب الثامن : القول في القرآن (١)', 3158, 3483),
    ('الباب الثامن : القول في القرآن (٢)', 3484, 3940),
    ('الباب التاسع : القول في الاستواء (١)', 3941, 4368),
    ('الباب التاسع : القول في الاستواء (٢)', 4369, 4732),
    ('الباب العاشر : الإيمان بالقدر (١)', 4733, 5338),
    ('الباب العاشر : الإيمان بالقدر (٢)', 5339, 5924),
    ('الباب الحادي عشر : وقوع أفعال العبد بمشيئة الله', 5925, 6304),
    ('الباب الثاني عشر : القول في الأطفال', 6305, 6645),
    ('الباب الثالث عشر : القول في الآجال والأرزاق', 6646, 6804),
    ('الباب الرابع عشر : القول في الإيمان (١)', 6805, 7248),
    ('الباب الرابع عشر : القول في الإيمان (٢)', 7249, 7638),
    ('الباب الرابع عشر : القول في الإيمان (٣)', 7639, 8083),
    ('الباب الخامس عشر : الإيمان بما أخبر عنه رسول الله (١)', 8084, 8362),
    ('الباب الخامس عشر : الإيمان بما أخبر عنه رسول الله (٢)', 8363, 8647),
    ('الباب السادس عشر : الإيمان بعذاب القبر', 8648, 8947),
    ('الباب السابع عشر : الاعتصام بالسنة واجتناب البدعة', 8948, 9367),
    ('الباب الثامن عشر : النهي عن مجالسة أهل البدع (١)', 9368, 9728),
    ('الباب الثامن عشر : النهي عن مجالسة أهل البدع (٢)', 9729, 10111),
    ('الباب التاسع عشر : إثبات نبوة محمد (١)', 10112, 10510),
    ('الباب التاسع عشر : إثبات نبوة محمد (٢)', 10511, 10975),
    ('الباب التاسع عشر : إثبات نبوة محمد (٣)', 10976, 11475),
    ('الباب التاسع عشر : إثبات نبوة محمد (٤)', 11476, 11958),
    ('الباب التاسع عشر : إثبات نبوة محمد (٥)', 11959, 12320),
    ('الباب العشرون : القول في كرامات الأولياء (١)', 12321, 12665),
    ('الباب العشرون : القول في كرامات الأولياء (٢)', 12666, 13111),
    ('الباب العشرون : القول في كرامات الأولياء (٣)', 13112, 13528),
    ('الباب الحادي والعشرون : تسمية الخلفاء (١)', 13529, 13816),
    ('الباب الحادي والعشرون : تسمية الخلفاء (٢)', 13817, 14128),
    ('الباب الثاني والعشرون : بيعة أبي بكر (١)', 14129, 14557),
    ('الباب الثاني والعشرون : بيعة أبي بكر (٢)', 14558, 14919),
    ('الباب الثالث والعشرون : استخلاف عمر', 14920, 15203),
    ('الباب الرابع والعشرون : استخلاف عثمان (١)', 15204, 15478),
    ('الباب الرابع والعشرون : استخلاف عثمان (٢)', 15479, 15750),
    ('الباب الرابع والعشرون : استخلاف عثمان (٣)', 15751, 16027),
    ('الباب الرابع والعشرون : استخلاف عثمان (٤)', 16028, 16258),
]

lines = SRC.read_text(encoding='utf-8').splitlines()


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


PAGE_MARKER = re.compile(r'كتاب.*الرشاد')
HEADING = re.compile(r'^#{1,4}\s*')
DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640\u06D6-\u06ED\u0610-\u061A]')


def strip_tashkeel(s):
    return DIACRITICS.sub('', s)


def _is_page_marker(s):
    t = strip_tashkeel(s)
    return 'كتاب' in t and 'الرشاد' in t


def _is_footnote_start(s):
    # note de bas de page : commence par « (١) » ou par « = » (artefact OCR du marqueur)
    return bool(re.match(r'^\(\d+\)', s) or re.match(r'^=', s))


def _ends_footnote(s):
    return s.rstrip().endswith('الفقير') or s.rstrip().endswith('الفقير.')

# longueur minimale d'un paragraphe (caractères) : en dessous, une ligne vide ou un
# saut de page ne coupe pas le paragraphe (le matn continue après les notes)
THRESHOLD = 1200


def clean_to_paragraphs(block_lines):
    """Nettoie un bloc de lignes sources et rend une liste de paragraphes
    (dict: text + notes), avec les notes « الفقير » réintégrées en fin de paragraphe."""
    paras = []
    cur = []
    cur_notes = []
    in_footnote = False
    footnote = None  # {'num': str, 'text': str}

    def flush():
        nonlocal cur, cur_notes
        if cur:
            paras.append({'text': ' '.join(cur), 'notes': list(cur_notes)})
            cur = []
            cur_notes = []

    def finalize_footnote():
        nonlocal footnote, cur_notes
        if footnote:
            txt = footnote['text'].strip()
            txt = re.sub(r'\s*الفقير\s*\.?\s*$', '', txt)
            txt = re.sub(r'\s*(اهـ?|ا هـ?)\s*\.?\s*$', '', txt).strip()
            for old, new in CORRECTIONS:
                txt = txt.replace(old, new)
            if txt:
                cur_notes.append(f'({footnote["num"]}) {txt}')
            footnote = None

    for ln in block_lines:
        s = ln.strip()
        if not s:
            if not in_footnote and len(' '.join(cur)) >= THRESHOLD:
                flush()
            continue
        # collecte d'une note de bas de page (… الفقير)
        if in_footnote:
            if _ends_footnote(s):
                footnote['text'] += ' ' + s
                finalize_footnote()
                in_footnote = False
            elif _is_page_marker(s) or re.match(r'^[٠-٩\s]+$', s):
                in_footnote = False  # saut de page : le matn suit, la note peut continuer
            else:
                footnote['text'] += ' ' + s
            continue
        # en-tête / pied de page « كتاب الاعتقاد والهداية إلى سبيل الرشاد … »
        if _is_page_marker(s):
            if len(' '.join(cur)) >= THRESHOLD:
                flush()
            continue
        # séparateurs / filigrane / HTML
        if s.startswith('---') or s.startswith('***') or 'CamScanner' in s or re.match(r'^[ـ_—–\-]{4,}\s*$', s):
            if len(' '.join(cur)) >= THRESHOLD:
                flush()
            continue
        if re.match(r'^</?(div|p|h[1-6]|br|center|b|i)', s) or s in ('</div>', '<br>', '<br/>'):
            continue
        # numéro de page isolé (chiffres arabes)
        if re.match(r'^[٠-٩\s]+$', s):
            continue
        # début (ou continuation « = ») d'une note
        if _is_footnote_start(s) or _ends_footnote(s):
            if re.match(r'^=', s):
                # continuation d'une note coupée par un saut de page
                if footnote is not None:
                    footnote['text'] += ' ' + s.lstrip('=').strip()
                else:
                    footnote = {'num': '؟', 'text': s.lstrip('=').strip()}
            else:
                m = re.match(r'^\((\d+)\)\s*(.*)$', s)
                footnote = {'num': m.group(1), 'text': m.group(2)} if m else {'num': '؟', 'text': s}
            if _ends_footnote(s):
                finalize_footnote()
                in_footnote = False
            else:
                in_footnote = True
            continue
        # texte du matn
        s = HEADING.sub('', s)
        s = re.sub(r'<[^>]+>', '', s)
        s = re.sub(r'&nbsp;', ' ', s)
        # on conserve les appels de note en ligne « (١) » pour le renvoi
        s = re.sub(r'\s+', ' ', s)
        s = s.strip()
        for old, new in CORRECTIONS:
            s = s.replace(old, new)
        if not s:
            continue
        cur.append(s)
        # saut de paragraphe après un marqueur de fin de section
        if re.search(r'[۞⊙◉۝○☉☼]\s*$', s):
            flush()
    if footnote is not None:
        finalize_footnote()
    flush()
    return paras


def lesson_html(d, prev, nxt):
    prev_h = f'<a href="{prev["num"]}">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
    next_h = f'<a href="{nxt["num"]}">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
    def render_para(p):
        html = f'      <p>{H.escape(p["text"])}</p>'
        if p['notes']:
            notes = ' · '.join(H.escape(n) for n in p['notes'])
            html += f'\n      <p class="note">{notes}</p>'
        return html
    paras = '\n'.join(render_para(p) for p in d['paragraphs'])
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{H.escape(d["title"])} — {TITLE} — {SHEIKH}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  <link rel="icon" href="/favicon.png" type="image/png"></head>
  <body>
    <div class="frame">
      <nav class="top">
        <a href="/">→ الرئيسية</a>
        <a href="{CATEGORY_URL}">↑ {CATEGORY_LABEL}</a>
      </nav>
      <header><img src="/logo.png" alt="الشعار" style="display:block;margin:0 auto .5rem;height:72px;width:auto;border-radius:50%;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(d["title"])}</h1>
        <p class="sub"><a href="{BIO_URL}">{SHEIKH}</a></p>
      </header>
      <div class="vnav">{prev_h}<a href="/itiqad/">↑ {TITLE}</a>{next_h}</div>
      <article>
{paras}
      </article>
      <div class="vnav" style="position:static;">{prev_h}<a href="/itiqad/">↑ {TITLE}</a>{next_h}</div>
      <div class="related">
        <div class="rt">عن المؤلف</div>
        <a href="{BIO_URL}">{BIO_LABEL}</a>
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def index_html(all_lessons):
    cards = '\n'.join(
        f'<a class="card" href="{x["num"]}"><span class="dot">{ar(x["num"])}</span>'
        f'<span class="label">{H.escape(x["title"])}</span></a>'
        for x in all_lessons)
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
      <nav class="top"><a href="/">→ الرئيسية</a><a href="{CATEGORY_URL}">↑ {CATEGORY_LABEL}</a></nav>
      <header>
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{TITLE}</h1>
        <p class="sub"><a href="{BIO_URL}">{SHEIKH}</a></p>
      </header>
      <div class="section-title">الدروس ({len(all_lessons)})</div>
      <div class="topics">
{cards}
      </div>
      <div class="related">
        <div class="rt">عن المؤلف</div>
        <a href="{BIO_URL}">{BIO_LABEL}</a>
      </div>
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


CSS = """
      :root { --cream:#faf6ee; --card:#fff; --ink:#3a3528; --green:#1e6b52; --green-dark:#15533f; --gold:#b48a3f; --border:#e7dcc3; }
      * { box-sizing:border-box; }
      body { margin:0; min-height:100vh; background:radial-gradient(circle at 50% 0%, #f3ead5 0%, var(--cream) 46%); color:var(--ink); font-family:'Noto Naskh Arabic','Amiri',serif; line-height:2.1; overflow-x:hidden; }
      .frame { max-width:820px; margin:0 auto; padding:2rem 1.25rem 4rem; }
      nav.top { display:flex; justify-content:space-between; align-items:center; gap:.75rem; padding-bottom:.8rem; border-bottom:1px solid var(--border); margin-bottom:1.4rem; }
      nav.top a { color:var(--green-dark); text-decoration:none; font-weight:600; }
      nav.top a:hover { color:var(--gold); }
      header { text-align:center; margin-bottom:1.4rem; }
      .basmala { font-size:1.25rem; font-weight:600; color:var(--green); }
      h1 { margin:.6rem 0 0; font-size:clamp(1.3rem,4vw,1.8rem); font-weight:700; color:var(--green-dark); line-height:1.7; }
      .sub { margin-top:.4rem; color:#7a6f58; font-size:1rem; }
      .sub a { color:var(--green-dark); text-decoration:none; border-bottom:1px dotted var(--gold); }
      .sub a:hover { color:var(--gold); }
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap; padding:.6rem .8rem; margin-bottom:1rem; border:1px solid #e5e0d4; border-radius:10px; background:#fff; }
      .vnav a { font-family:inherit; font-size:1rem; padding:.3rem .9rem; text-decoration:none; background:var(--green); color:#fff; border-radius:8px; }
      .vnav a.disabled { opacity:.4; pointer-events:none; }
      article { font-size:1.08rem; text-align:justify; overflow-wrap:break-word; }
      article p { margin:.55rem 0; }
      .note { color:#57534e; font-size:0.94em; }
      .section-title { margin:1.6rem 0 .8rem; font-size:1.15rem; font-weight:600; color:var(--gold); }
      .topics { display:grid; grid-template-columns:1fr; gap:.5rem; }
      .card { display:flex; gap:.7rem; align-items:center; background:var(--card); border:1px solid var(--border); border-radius:12px; padding:.6rem .9rem; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .dot { flex:0 0 auto; width:1.8rem; height:1.8rem; display:flex; align-items:center; justify-content:center; border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; }
      .card .label { font-weight:600; }
      .related { margin-top:2rem; padding:1rem 1.2rem; border-top:2px solid var(--border); text-align:center; }
      .related .rt { font-weight:700; color:var(--gold); margin-bottom:.6rem; }
      .related a { display:inline-block; margin:.2rem .4rem; padding:.3rem .9rem; background:var(--card); border:1px solid var(--border); border-radius:8px; text-decoration:none; color:var(--green-dark); }
      .related a:hover { border-color:var(--gold); }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
"""


def main():
    lessons = []
    for num, (title, start, end) in enumerate(LESSONS, start=1):
        block = lines[start - 1:end]
        paragraphs = clean_to_paragraphs(block)
        lessons.append({'num': num, 'title': title, 'paragraphs': paragraphs})

    # réécrit toutes les leçons (idempotent) et l'index
    for i, d in enumerate(lessons):
        prev = lessons[i - 1] if i > 0 else None
        nxt = lessons[i + 1] if i < len(lessons) - 1 else None
        (OUT / f'{d["num"]}.html').write_text(lesson_html(d, prev, nxt), encoding='utf-8')
    (OUT / 'index.html').write_text(index_html(lessons), encoding='utf-8')

    # supprime les leçons obsolètes (numéro > nombre de leçons)
    for f in OUT.glob('[0-9]*.html'):
        n = int(f.stem)
        if n > len(lessons):
            f.unlink()

    next_line = lessons[-1]['title'] and (LESSONS[-1][2] + 1) or 1
    state = {
        'source': str(SRC),
        'total_lessons': len(LESSONS),
        'next_line': LESSONS[-1][2] + 1,
        'lessons': [
            {'num': d['num'], 'title': d['title'], 'start': LESSONS[d['num'] - 1][1], 'end': LESSONS[d['num'] - 1][2]}
            for d in lessons
        ],
    }
    PROGRESS.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{len(lessons)} leçons écrites dans {OUT} (reprise à la ligne {state["next_line"]})')


if __name__ == '__main__':
    main()
