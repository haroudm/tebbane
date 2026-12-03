#!/usr/bin/env python3
"""Génère ticker.js : la bande défilante des titres du site (livres + leçons),
dans l'ordre : catégorie puis livres puis leçons."""
import re
import json
from pathlib import Path

ROOT = Path('/media/malek/DONNEES/pydev/tebbane')
OUT = ROOT / 'ticker.js'

# (fichier_index, url, dossier_leçons ou None)
BOOKS = [
    ('aqeedah.html', '/aqeedah', None),
    ('aqida.html', '/aqida', None),
    ('itiqad/index.html', '/itiqad/', 'itiqad'),
    ('tahawiyya/index.html', '/tahawiyya/', 'tahawiyya'),
    ('tajweed.html', '/tajweed', None),
    ('fath-al-aqfal.html', '/fath-al-aqfal', None),
    ('taqrib-al-manal.html', '/taqrib-al-manal', None),
    ('jazariyya/index.html', '/jazariyya/', 'jazariyya'),
    ('al-durar-al-lawami.html', '/al-durar-al-lawami', None),
    ('sharh-al-durar-al-lawami/index.html', '/sharh-al-durar-al-lawami/', 'sharh-al-durar-al-lawami'),
    ('ilm-addin-addaruri.html', '/ilm-addin-addaruri', None),
    ('bahjat-al-nazar.html', '/bahjat-al-nazar', None),
    ('izhar-al-ifadat/index.html', '/izhar-al-ifadat/', 'izhar-al-ifadat'),
    ('akhdari/index.html', '/akhdari/', 'akhdari'),
    ('mushaf.html', '/mushaf', None),
    ('tafseer.html', '/tafseer', 'tafseer'),
    ('dourous/index.html', '/dourous/', 'dourous'),
    ('tafaaseer/index.html', '/tafaaseer/', 'tafaaseer'),
    ('tarajim/index.html', '/tarajim/', 'tarajim'),
    ('shuruh-assunnah/index.html', '/shuruh-assunnah/', 'shuruh-assunnah'),
    ('fiqh-maliki/index.html', '/fiqh-maliki/', 'fiqh-maliki'),
]


def h1_of(path: Path):
    try:
        html = path.read_text(encoding='utf-8')
    except FileNotFoundError:
        return None
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.DOTALL)
    if not m:
        return None
    t = re.sub(r'<[^>]+>', '', m.group(1))
    t = t.replace('&amp;', '&').replace('&nbsp;', ' ')
    return re.sub(r'\s+', ' ', t).strip()


items = []
for index_file, url, dirname in BOOKS:
    t = h1_of(ROOT / index_file)
    if t:
        items.append({'t': t, 'u': url})
    if dirname:
        d = ROOT / dirname
        if d.is_dir():
            nums = sorted(int(p.stem) for p in d.glob('[0-9]*.html'))
            for n in nums:
                lt = h1_of(d / f'{n}.html')
                if lt:
                    items.append({'t': lt, 'u': f'/{dirname}/{n}'})

data_js = json.dumps(items, ensure_ascii=False)

js = f'''/* Bande défilante — générée par scripts/build_ticker.py (ne pas éditer) */
(function () {{
  'use strict';
  var DATA = {data_js};
  var BASE = 170; // durée de base (s) pour un tour complet, vitesse 1x
  function esc(s) {{
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }}
  function build() {{
    var track = document.getElementById('ticker-track');
    if (!track) return;
    var seg = DATA.map(function (it) {{
      return '<a href="' + it.u + '">' + esc(it.t) + '</a>';
    }}).join('<span class="tick-sep">•</span>');
    // dupliqué pour une boucle continue
    track.innerHTML = seg + '<span class="tick-sep">•</span>' + seg;
    // contrôle de vitesse : facteur 4 (1/4) à 16 (1/16) de la vitesse de base
    var slider = document.getElementById('ticker-speed');
    if (slider) {{
      var apply = function () {{
        track.style.animationDuration = (BASE * (+slider.value)) + 's';
      }};
      apply();
      slider.addEventListener('input', apply);
    }}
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
