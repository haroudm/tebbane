#!/usr/bin/env python3
"""Génère ticker.js : la bande défilante des titres du site (livres + leçons),
dans l'ordre : catégorie puis livres puis leçons. Chaque titre porte la couleur
de sa catégorie (le fond change donc quand on change de catégorie)."""
import re
import json
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'ticker.js'

# Couleurs par catégorie (fond des puces, texte blanc)
COLORS = ['#15533f', '#0f766e', '#9a3412', '#1e40af', '#6d28d9',
          '#be185d', '#0e7490', '#3f6212', '#3730a3', '#991b1b', '#a16207']

# (fichier_index, url, dossier_leçons ou None)
CATEGORIES = [
    ('العقيدة', [
        ('aqeedah.html', '/aqeedah', None),
        ('aqida.html', '/aqida', None),
        ('sirat/index.html', '/sirat/', 'sirat'),
        ('itiqad/index.html', '/itiqad/', 'itiqad'),
        ('tahawiyya/index.html', '/tahawiyya/', 'tahawiyya'),
        ('sanusiyya/index.html', '/sanusiyya/', 'sanusiyya'),
    ]),
    ('التجويد', [
        ('tajweed.html', '/tajweed', None),
        ('fath-al-aqfal.html', '/fath-al-aqfal', None),
        ('taqrib-al-manal.html', '/taqrib-al-manal', None),
        ('jazariyya/index.html', '/jazariyya/', 'jazariyya'),
        ('al-durar-al-lawami.html', '/al-durar-al-lawami', None),
        ('sharh-al-durar-al-lawami/index.html', '/sharh-al-durar-al-lawami/', 'sharh-al-durar-al-lawami'),
        ('shatibiyya/index.html', '/shatibiyya/', 'shatibiyya'),
    ]),
    ('علم الدين الضروري', [
        ('ilm-addin-addaruri.html', '/ilm-addin-addaruri', None),
        ('bahjat-al-nazar.html', '/bahjat-al-nazar', None),
        ('izhar-al-ifadat/index.html', '/izhar-al-ifadat/', 'izhar-al-ifadat'),
        ('akhdari/index.html', '/akhdari/', 'akhdari'),
    ]),
    ('مصحف ورش', [
        ('mushaf.html', '/mushaf', None),
    ]),
    ('التفسير', [
        ('tafseer.html', '/tafseer', 'tafseer'),
    ]),
    ('الدروس', [
        ('dourous/index.html', '/dourous/', 'dourous'),
        ('shuab/index.html', '/shuab/', 'shuab'),
        ('tark-al-amal-yawm-al-jumua.html', '/tark-al-amal-yawm-al-jumua', None),
        ('sharh-bad-ibarat-al-tahawiyya.html', '/sharh-bad-ibarat-al-tahawiyya', None),
        ('souhnoun/index.html', '/souhnoun/', 'souhnoun'),
    ]),
    ('التفاسير', [
        ('tafaaseer/index.html', '/tafaaseer/', 'tafaaseer'),
    ]),
    ('التراجم', [
        ('tarajim/index.html', '/tarajim/', 'tarajim'),
    ]),
    ('شروح و متون السنة', [
        ('shuruh-assunnah/index.html', '/shuruh-assunnah/', None),
        ('shuruh-assunnah/arbaoun-nawawiyya/index.html', '/shuruh-assunnah/arbaoun-nawawiyya/', None),
        ('shuruh-assunnah/arbaoun-nawawiyya/sharh-tariq/index.html', '/shuruh-assunnah/arbaoun-nawawiyya/sharh-tariq/', 'shuruh-assunnah/arbaoun-nawawiyya/sharh-tariq'),
        ('muwatta/index.html', '/muwatta/', 'muwatta'),
        ('adab/index.html', '/adab/', 'adab'),
    ]),
    ('الفقه المالكي', [
        ('fiqh-maliki/index.html', '/fiqh-maliki/', None),
        ('fiqh-maliki/al-misk-al-atir/index.html', '/fiqh-maliki/al-misk-al-atir/', 'fiqh-maliki/al-misk-al-atir'),
        ('fayd/index.html', '/fayd/', 'fayd'),
        ('fiqh-maliki/ad-durar-as-saniyya/index.html', '/fiqh-maliki/ad-durar-as-saniyya/', 'fiqh-maliki/ad-durar-as-saniyya'),
        ('fiqh-maliki/masail-as-siyam/index.html', '/fiqh-maliki/masail-as-siyam/', 'fiqh-maliki/masail-as-siyam'),
    ]),
    ('مناسبات إسلامية', [
        ('munasabat-islamiyya/index.html', '/munasabat-islamiyya/', None),
        ('munasabat-islamiyya/ras-assana-al-hijriyya/index.html', '/munasabat-islamiyya/ras-assana-al-hijriyya/', 'munasabat-islamiyya/ras-assana-al-hijriyya'),
        ('munasabat-islamiyya/ashura/index.html', '/munasabat-islamiyya/ashura/', 'munasabat-islamiyya/ashura'),
        ('munasabat-islamiyya/mawlid/index.html', '/munasabat-islamiyya/mawlid/', 'munasabat-islamiyya/mawlid'),
        ('munasabat-islamiyya/isra-wal-miraj/index.html', '/munasabat-islamiyya/isra-wal-miraj/', 'munasabat-islamiyya/isra-wal-miraj'),
        ('munasabat-islamiyya/ramadan/index.html', '/munasabat-islamiyya/ramadan/', 'munasabat-islamiyya/ramadan'),
        ('munasabat-islamiyya/eid-al-fitr/index.html', '/munasabat-islamiyya/eid-al-fitr/', 'munasabat-islamiyya/eid-al-fitr'),
        ('munasabat-islamiyya/eid-al-adha/index.html', '/munasabat-islamiyya/eid-al-adha/', 'munasabat-islamiyya/eid-al-adha'),
    ]),
]


def h1_of(path: Path):
    try:
        html = path.read_text(encoding='utf-8')
    except FileNotFoundError:
        return None
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.DOTALL)
    if not m:
        m = re.search(r'<title[^>]*>(.*?)</title>', html, re.DOTALL)
    if not m:
        return None
    t = re.sub(r'<[^>]+>', '', m.group(1))
    t = t.replace('&amp;', '&').replace('&nbsp;', ' ')
    # retirer un éventuel suffixe « — nom du site »
    t = re.split(r'\s*[—–-]\s*', t)[0]
    return re.sub(r'\s+', ' ', t).strip()


items = []
for ci, (_name, books) in enumerate(CATEGORIES):
    color = COLORS[ci % len(COLORS)]
    for index_file, url, dirname in books:
        t = h1_of(ROOT / index_file)
        if t:
            items.append({'t': t, 'u': url, 'c': color})
        if dirname:
            d = ROOT / dirname
            if d.is_dir():
                nums = sorted(int(p.stem) for p in d.glob('[0-9]*.html'))
                for n in nums:
                    lt = h1_of(d / f'{n}.html')
                    if lt:
                        items.append({'t': lt, 'u': f'/{dirname}/{n}', 'c': color})
                # index des sous-dossiers (livres imbriqués, ex. muwatta/book-1/)
                for sub in sorted(p for p in d.iterdir() if p.is_dir()):
                    idx = sub / 'index.html'
                    if idx.exists():
                        lt = h1_of(idx)
                        if lt:
                            items.append({'t': lt, 'u': f'/{dirname}/{sub.name}/', 'c': color})

data_js = json.dumps(items, ensure_ascii=False)

js = f'''/* Bande défilante — générée par scripts/build_ticker.py (ne pas éditer) */
(function () {{
  'use strict';
  var DATA = {data_js};
  var BASE = 340; // durée de base (s) pour un tour complet, vitesse 1x (ralentie 2x)
  function esc(s) {{
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }}
  function build() {{
    var track = document.getElementById('ticker-track');
    if (!track) return;
    var seg = DATA.map(function (it) {{
      return '<a href="' + it.u + '" style="background:' + it.c + '">' + esc(it.t) + '</a>';
    }}).join('<span class="tick-sep">•</span>');
    // dupliqué pour une boucle continue
    track.innerHTML = seg + '<span class="tick-sep">•</span>' + seg;
    // défilement par scrollLeft (les liens restent cliquables — pas de transform)
    var ticker = track.parentElement;
    if (!ticker) return;
    var slider = document.getElementById('ticker-speed');
    var pxPerSec = 0;
    var applySpeed = function () {{
      var factor = slider ? (+slider.value) : 16;
      pxPerSec = (track.scrollWidth / 2) / (BASE * factor);
    }};
    applySpeed();
    if (slider) slider.addEventListener('input', applySpeed);
    // pause au survol / au pointeur (lecture + tap stable)
    var paused = false;
    ticker.addEventListener('mouseenter', function () {{ paused = true; }});
    ticker.addEventListener('mouseleave', function () {{ paused = false; }});
    ticker.addEventListener('pointerdown', function () {{ paused = true; }});
    ticker.addEventListener('pointerup', function () {{ setTimeout(function () {{ paused = false; }}, 1200); }});
    ticker.addEventListener('pointercancel', function () {{ paused = false; }});
    // boucle scrollLeft
    var last = performance.now();
    var step = function (now) {{
      var dt = (now - last) / 1000;
      last = now;
      if (!paused) {{
        var half = track.scrollWidth / 2;
        if (ticker.scrollLeft >= half) {{
          ticker.scrollLeft -= half;
        }} else {{
          ticker.scrollLeft += pxPerSec * dt;
        }}
      }}
      requestAnimationFrame(step);
    }};
    requestAnimationFrame(step);
  }}
  if (document.readyState === 'loading') {{
    document.addEventListener('DOMContentLoaded', build);
  }} else {{
    build();
  }}
}})();
'''

OUT.write_text(js, encoding='utf-8')
print(f'{len(items)} titres → {OUT.name}')
