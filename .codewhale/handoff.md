# Session handoff — tebbane (2026-11-30)

## État
- Site : **https://tebbane.pages.dev/** (projet `tebbane`, compte `haroudm`).
- Tafseer de **بهجة النظر** fiabilisé, commité (`d6d513f`) et déployé.

## Fait cette session
- `_insert_tafseer.py` (idempotent) : insère `تفسيرها … انتهى بفضل الله تفسيرها`
  après chaque verset cité dans `bahjat-al-nazar.html`.
- Méthode : squelette de consonnes (retire diacritiques/alef/hamza/tatweel) +
  alignement verset↔bloc par DP (ordre + couverture complète) → coupe précise.
- Bugs signalés corrigés : [٩] البقرة 163 (arrêt à إلهًا), [١١١] الحديد 3 (sans يم),
  [١٢] البقرة 255, [٥] محمد 19 (فأمر بالعمل بعد العلم), [١٠] الإخلاص 1.
- Styles `.tafseer` (gris) / `.tafseer-mark` (rouge gras) ajoutés au `<style>`.
- **36 versets insérés automatiquement** (72 balises, 0 doublon, balises HTML équilibrées).

## Reste à faire (manuel, ~31 versets)
`python3 _insert_tafseer.py` affiche le rapport OK/FAIL/SKIP. Les cas restants :
- **N° de verset erroné dans le livre (OCR)** : المائدة 2 (cité « 4 »), آل عمران 29
  (cité « 49 »), الأنعام 59 (cité « 95 »), البقرة 24 (cité « 42 »), فاطر (35:3), etc.
- **Citations multi-versets** : النجم 3-4, القلم 11, الأنعام 76, الأنبياء 63.
- **Tafseer absent de la source MTN** : الزخرف 15, إبراهيم 10, الأنبياء 18, الحج 7,
  النساء 164, التوبة 100, النجم 27, الأعراف 8, البقرة 42…

## Scripts
- `python3 _insert_tafseer.py` — ré-insertion (idempotent, à lancer sur un fichier
  propre : `git checkout 1de1b6f -- bahjat-al-nazar.html` d'abord si besoin).
- Sources : `tafseer/<sourate>.html` (blocs mot-à-mot), Hafs =
  `/media/malek/DONNEES/pydev/geberlms/input/forcastedcourses/qurandb/tafseerinput/quran_hafs_alignedwithTafseer.json`.

## Déploiement
- `git push origin main` + `wrangler pages deploy /media/malek/DONNEES/pydev/tebbane --project-name tebbane`
  (wrangler : `/media/malek/DONNEES/pydev/geberlms/node_modules/.bin/wrangler`).
