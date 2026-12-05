#!/usr/bin/env python3
"""Génère les leçons de la catégorie « الدّروس العامّة » (souhnoun.com) :
498 articles → 498 leçons autonomes dans souhnoun/.
Texte pris tel quel (sans modification), notes de bas de page en vert foncé."""
import json
import re
import html as H
import subprocess
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
SRC_LIST = ROOT / 'souhnounArticles-5dec.txt'
OUT = ROOT / 'souhnoun'
OUT.mkdir(parents=True, exist_ok=True)

CATEGORY_TITLE = 'الدّروس العامّة'
SOURCE_SITE = 'موقع سحنون — souhnoun.com'

FOOT_REF = re.compile(r'^\(\s*\d+\s*\)')


def read_article_list():
    """Lit souhnounArticles-5dec.txt → liste de (titre, lien)."""
    items = []
    text = SRC_LIST.read_text(encoding='utf-8')
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = re.match(r'^\d+\.\s+(.+)$', lines[i].strip())
        if m:
            title = m.group(1).strip()
            link = lines[i + 1].strip() if i + 1 < len(lines) else ''
            items.append((title, link))
            i += 3
        else:
            i += 1
    return items


def fetch_contents():
    """Récupère le contenu (HTML) de chaque article via l'API WordPress.
    Retourne un dict lien → contenu."""
    import urllib.parse
    contents = {}
    for page in range(1, 10):
        url = ("https://www.souhnoun.com/wp-json/wp/v2/posts?categories=18"
               "&per_page=100&_fields=link,content&page=" + str(page))
        out = subprocess.run(['curl', '-sS', '-A', 'Mozilla/5.0', url],
                             capture_output=True, text=True, timeout=60)
        try:
            data = json.loads(out.stdout)
        except json.JSONDecodeError:
            break
        if not isinstance(data, list) or not data:
            break
        for it in data:
            # lien décodé (lisible) comme clé
            link = urllib.parse.unquote(it['link'])
            contents[link] = it['content']['rendered']
    return contents


def extract(content_html):
    """Extrait (paragraphes, notes) depuis le HTML de l'article.
    Retourne (body: list[str], notes: list[str])."""
    paras = re.findall(r'<p[^>]*>(.*?)</p>', content_html, re.S)
    if not paras:
        # certains articles utilisent des <div> au lieu de <p>
        paras = re.findall(r'<div[^>]*>(.*?)</div>', content_html, re.S)
    body = []
    notes = []
    in_notes = False
    for raw in paras:
        # séparer les <br /> en lignes
        txt = re.sub(r'<br\s*/?>', '\n', raw)
        txt = re.sub(r'<[^>]+>', '', txt)
        txt = H.unescape(txt).strip()
        if not txt:
            continue
        # détecter le bloc de notes (ligne(s) commençant par (N))
        pieces = [p.strip() for p in txt.split('\n') if p.strip()]
        if pieces and all(FOOT_REF.match(p) for p in pieces):
            notes.extend(pieces)
            in_notes = True
            continue
        if in_notes:
            # après les notes, retour au corps (peu probable)
            in_notes = False
        body.append(txt)
    return body, notes


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


DIAC = str.maketrans({c: None for c in 'ًٌٍَُِّْٰ'})
TITLE_CORRECTIONS = {
    'الناس ثلاثة': 'الناس ثلاثة ومع شرح الحديث لا تشد الرحال إلا إلى ثلاثة مساجد',
}


def clean_title(t):
    t = t.translate(DIAC).strip()
    return TITLE_CORRECTIONS.get(t, t)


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
      article { font-size:1.1rem; text-align:justify; }
      article p { margin:.6rem 0; }
      .notes { margin-top:1.8rem; padding:1rem 1.2rem; background:#eef6ef;
        border:1px solid #bcd9c6; border-radius:10px; }
      .notes-title { font-weight:700; color:#14532d; margin-bottom:.5rem; }
      .note-entry { color:#1a5c3a; font-size:.92rem; margin:.25rem 0; }
      footer { margin-top:2.5rem; text-align:center; font-size:.85rem; color:#a89a7d; }
      .topics { display:grid; gap:.7rem; }
      .card { display:flex; align-items:center; gap:.8rem; padding:.8rem 1rem; background:var(--card);
        border:1px solid var(--border); border-radius:12px; text-decoration:none; color:var(--ink); }
      .card:hover { transform:translateY(-2px); border-color:var(--gold); }
      .card .dot { flex:0 0 auto; min-width:2.2rem; height:2rem; display:grid; place-items:center;
        border-radius:50%; background:var(--green); color:#fff; font-size:.75rem; padding:0 .4rem; }
      .card .label { font-size:1rem; font-weight:600; }
"""


def shell(title, sub, body, nav_html):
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
      <nav class="top">{nav_html}</nav>
      <header><img src="/logo2.jpg" alt="الشعار" style="display:block;margin:0 auto .8rem;width:100%;max-width:640px;height:auto;">
        <div class="basmala">بِسْمِ اللهِ الرَّحْمَنِ الرَّحِيمِ</div>
        <h1>{H.escape(title)}</h1>
        {('<p class="sub">' + sub + '</p>') if sub else ''}
      </header>
      {body}
      <footer>﴿ رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ ﴾</footer>
    </div>
  </body>
</html>
'''


def build():
    items = read_article_list()
    print(f'{len(items)} articles lus dans {SRC_LIST.name}')
    contents = fetch_contents()
    print(f'{len(contents)} contenus récupérés')

    # associer contenu à chaque article (par lien)
    data = []
    for title, link in items:
        content = contents.get(link, '')
        body, notes = extract(content) if content else ([], [])
        data.append({'title': clean_title(title), 'link': link, 'body': body, 'notes': notes})

    # pages
    for f in OUT.glob('[0-9]*.html'):
        f.unlink()
    for i, d in enumerate(data, 1):
        prev = i - 1 if i > 1 else None
        nxt = i + 1 if i < len(data) else None
        phtml = f'<a href="{prev}.html">← السابق</a>' if prev else '<a class="disabled">← السابق</a>'
        nhtml = f'<a href="{nxt}.html">التالي →</a>' if nxt else '<a class="disabled">التالي →</a>'
        nav = f'<a href="/">→ الرئيسية</a><a href="/souhnoun/">↑ {H.escape(CATEGORY_TITLE)}</a>'
        vnav = f'<div class="vnav">{phtml}<a href="/souhnoun/">↑ {H.escape(CATEGORY_TITLE)}</a>{nhtml}</div>'
        body_html = '<article>\n' + '\n'.join(f'<p>{H.escape(p)}</p>' for p in d['body']) + '\n</article>'
        if d['notes']:
            body_html += ('\n<div class="notes"><div class="notes-title">الهوامش</div>'
                          + '\n'.join(f'<div class="note-entry">{H.escape(n)}</div>' for n in d['notes'])
                          + '</div>')
        (OUT / f'{i}.html').write_text(
            shell(d['title'], '', vnav + body_html, nav), encoding='utf-8')

    # index
    cards = '\n'.join(
        f'<a class="card" href="{i}.html"><span class="dot">{ar(i)}</span>'
        f'<span class="label">{H.escape(d["title"])}</span></a>'
        for i, d in enumerate(data, 1))
    idx_body = f'<div class="topics">\n{cards}\n</div>'
    (OUT / 'index.html').write_text(
        shell(CATEGORY_TITLE, f'{ar(len(data))} درسًا',
              idx_body, '<a href="/">→ الرئيسية</a>'), encoding='utf-8')

    print(f'{len(data)} leçons écrites dans {OUT}')


if __name__ == '__main__':
    build()
