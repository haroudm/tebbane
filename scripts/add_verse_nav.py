#!/usr/bin/env python3
"""
Ajoute la navigation entre versets au tafseer d'une sourate :
  - ancres id="v-N" sur les blocs de tafseer qui commencent un verset,
  - menu déroulant « الانتقال إلى آية »,
  - boutons « السابقة / التالية » (petit script inline).

Usage :
  python3 scripts/add_verse_nav.py 2     # sourate 2 uniquement
  python3 scripts/add_verse_nav.py all   # toutes les sourates
"""
import re
import sys
import html as H
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAFSEER_DIR = ROOT / 'tafseer'

DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

def ar(n: int) -> str:
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

CSS = """
      .vnav { display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap:wrap; padding:.6rem .8rem; margin-bottom:1rem; border:1px solid #e5e0d4; border-radius:10px; background:#fff; position:sticky; top:0; z-index:10; }
      .vnav select { font-family:inherit; font-size:1rem; padding:.3rem .5rem; border:1px solid #d8d2c4; border-radius:8px; background:#fff; max-width:10rem; }
      .vnav button { font-family:inherit; font-size:1rem; padding:.3rem .9rem; cursor:pointer; background:#1e6b52; color:#fff; border:none; border-radius:8px; }
      .vnav button:hover { background:#15533f; }
      .vnav .vnum { font-weight:700; min-width:3.4rem; text-align:center; }
"""

JS = """
<script>
(function(){
  var anchors = Array.prototype.slice.call(document.querySelectorAll('.tafseer [id^="v-"]'))
    .map(function(el){ return parseInt(el.id.slice(2), 10); })
    .filter(function(n){ return !isNaN(n); });
  var select = document.getElementById('verseSelect');
  var vnum = document.getElementById('vnum');
  function el(n){ return document.getElementById('v-' + n); }
  function currentVerse(){
    var cur = anchors[0];
    for (var i = 0; i < anchors.length; i++){
      var e = el(anchors[i]);
      if (e && e.getBoundingClientRect().top <= 140) cur = anchors[i];
    }
    return cur;
  }
  function show(n){
    vnum.textContent = 'آية ' + String(n).replace(/[0-9]/g, function(d){ return '٠١٢٣٤٥٦٧٨٩'[d]; });
    if (select) select.value = String(n);
  }
  function go(n){
    var e = el(n);
    if (e){ e.scrollIntoView({block:'start', behavior:'smooth'}); show(n); }
  }
  document.getElementById('prevVerse').addEventListener('click', function(){
    var i = anchors.indexOf(currentVerse());
    if (i > 0) go(anchors[i-1]);
  });
  document.getElementById('nextVerse').addEventListener('click', function(){
    var i = anchors.indexOf(currentVerse());
    if (i >= 0 && i < anchors.length-1) go(anchors[i+1]);
  });
  select.addEventListener('change', function(){
    if (select.value !== '') go(parseInt(select.value, 10));
  });
  window.addEventListener('scroll', function(){ show(currentVerse()); }, {passive:true});
  if (anchors.length) show(anchors[0]);
})();
</script>
"""

def process(surah_html: Path):
    s = surah_html.read_text(encoding='utf-8')

    # idempotence : ne pas traiter deux fois
    if 'id="verseSelect"' in s:
        print(f'  {surah_html.name} : déjà traité, ignoré')
        return 0

    # 1) ancres sur les blocs de tafseer qui commencent un verset
    sec_start = s.find('<section class="tafseer">')
    if sec_start < 0:
        print(f'  (pas de section tafseer)')
        return 0
    sec_end = s.find('</section>', sec_start)
    section = s[sec_start:sec_end]
    verse_nums = []

    def add_anchor(m):
        block = m.group(0)
        inner = m.group(1)
        text = re.sub(r'<[^>]+>', '', H.unescape(inner))
        mm = re.match(r'^\s*-?\s*([0-9]+)\s*[-ـ]?\s*', text)
        if mm:
            n = int(mm.group(1))
            verse_nums.append(n)
            return f'<p class="t" id="v-{n}">{inner}</p>'
        return block

    section = re.sub(r'<p class="t">(.*?)</p>', add_anchor, section, flags=re.DOTALL)
    s = s[:sec_start] + section + s[sec_end:]

    # 2) options du menu déroulant
    opts = '\n'.join(f'<option value="{n}">{ar(n)}</option>' for n in verse_nums)
    nav = (
        '<div class="vnav">\n'
        '  <button type="button" id="prevVerse">← السابقة</button>\n'
        '  <span class="vnum" id="vnum">آية —</span>\n'
        '  <button type="button" id="nextVerse">التالية →</button>\n'
        '  <select id="verseSelect" aria-label="الانتقال إلى آية">\n'
        '    <option value="">الانتقال إلى آية…</option>\n'
        + opts +
        '\n  </select>\n</div>\n'
    )

    # 3) insérer le CSS
    s = s.replace('</style>', CSS + '\n    </style>', 1)

    # 4) insérer la barre de navigation après le sous-titre
    m = re.search(r'<p class="sub">.*?</p>', s)
    if m:
        s = s[:m.end()] + '\n' + nav + s[m.end():]
    else:
        # sinon après le h1
        m = re.search(r'<h1>.*?</h1>', s)
        if m:
            s = s[:m.end()] + '\n' + nav + s[m.end():]

    # 5) insérer le script avant </body>
    s = s.replace('</body>', JS + '\n</body>', 1)

    surah_html.write_text(s, encoding='utf-8')
    return len(verse_nums)

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else '2'
    if arg == 'all':
        targets = sorted(TAFSEER_DIR.glob('*.html'), key=lambda p: int(p.stem))
    else:
        n = int(arg)
        targets = [TAFSEER_DIR / f'{n}.html']
    for p in targets:
        if not p.exists():
            print(f'{p.name}: introuvable')
            continue
        cnt = process(p)
        print(f'{p.name}: {cnt} versets ancrés')

if __name__ == '__main__':
    main()
