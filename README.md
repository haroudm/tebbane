# موقع الشيخ العربي التبّان رحمه الله — `tebbane`

Site statique des livres du Cheikh **Mohamed Al-Arabi At-Tabban** (Rahimahullah).
Hébergé sur **Cloudflare Pages**, déployé à l'adresse
<https://tebbane.pages.dev/>.

> Dépôt : `haroudm/tebbane` — branche `main`.
> Aucun framework : pages HTML/CSS statiques, une page par livre ou catégorie.

---

## Règles permanentes

- **Aucune mention de `المكتبة الشاملة` / `Shamela`** ne doit apparaître dans le
  contenu publié (métadonnées, en-têtes, pieds de page). Le script
  `build_riyad_lot1.py` applique un filtre `strip_shamela` à cet effet.
- **Aucune mention de `د. كمال الحوت` / `قطوف الرياحين`** dans le contenu publié
  (l'ancienne approche `charh-riyad` a été supprimée).

---

## 1. Structure du projet

| Fichier | Rôle |
|---|---|
| `index.html` | Accueil : navigation par catégories |
| `aqeedah.html` | Catégorie **العقيدة** (lien vers le livre) |
| `aqida.html` | Livre **مختصر عقيدة أهل السنة** |
| `tajweed.html` | Catégorie **التجويد** (lien vers les deux livres) |
| `fath-al-aqfal.html` | Livre **فتح الأقفال** |
| `taqrib-al-manal.html` | Livre **تقريب المنال — شرح تحفة الأطفال** |
| `ilm-addin-addaruri.html` | Catégorie **علم الدين الضروري** |
| `bahjat-al-nazar.html` | Livre **بهجة النظر** (Q&A, 241 questions) |
| `tarjama.html` | **ترجمة** du Cheikh |
| `mushaf.html` | **مصحف ورش** avec tafseer |
| `thumn.html` | Index du mushaf (découpage en *thumn*) |
| `viewer.js` | Logique du lecteur du mushaf |
| `tafseer/` | Tafseer mot-à-mot, 114 fichiers `1.html` → `114.html` |
| `input/` | Sources OCR des livres (`.txt` / `.md`) |
| `_insert_tafseer.py` | Script d'insertion du tafseer dans بهجة النظر (idempotent) |

Les styles sont **inline dans chaque page** (bloc `<style>`), pour que chaque
fichier soit autonome.

---

## 2. Cartographie des catégories

- **العقيدة** (`aqeedah.html`) → `aqida.html` — *مختصر عقيدة أهل السنة*.
- **التجويد** (`tajweed.html`) → `fath-al-aqfal.html` + `taqrib-al-manal.html`.
- **علم الدين الضروري** (`ilm-addin-addaruri.html`) → `bahjat-al-nazar.html`.
- **ترجمة** (`tarjama.html`).
- **مصحف ورش** (`mushaf.html` → `thumn.html`).

---

## 3. Décisions de contenu (historique)

- **Catégorie Tajweed** : créée sous le nom erroné « Tadjeed », renommée
  « Tajweed », puis retirée, enfin **rétablie** avec deux livres :
  *فتح الأقفال* et *تقريب المنال (شرح تحفة الأطفال)*.
- **Catégorie العقيدة** : ne contient que *مختصر عقيدة أهل السنة* (texte qui
  existait à l'origine sans catégorie).

---

## 4. Mushaf (Warsh)

- Deux modes de lecture : **page unique** et **حفظ (memorize)**.
- **Marge** : ajoutée à droite quand la page est à droite (elle sortait de
  l'écran en mode page unique / memorize).
- **Fonte** : taille par défaut **28 px**, réglable via un **slider**
  (`min=16`, `max=60`, `step=1`) — le même contrôle que le mode memorize.
- **Swipe** : ignoré lorsque du texte est sélectionné (`viewer.js`), afin
  d'éviter un changement de page involontaire lors de la sélection d'un verset.
- Versets en **Warsh** (pas de conversion depuis Hafs).

---

## 5. Tafseer de بهجة النظر

Le livre *بهجة النظر* cite des versets du Coran ; après chaque verset on insère
son tafseer (interprétation mot-à-mot).

### Balises et styles
```
تفسيرها  <texte du tafseer>  انتهى بفضل الله تفسيرها
```
- `تفسيرها` et `انتهى بفضل الله تفسيرها` → **rouge + gras** (`.tafseer-mark`).
- Le texte du tafseer → **gris** (`.tafseer`).

### Sources
- **Texte du tafseer** : `tafseer/<sourate>.html` (blocs mot-à-mot, 114 sourates).
  C'est la **seule source** du tafseer.
- **Versets cités dans le livre** : en **Hafs**, alignés sur
  `quran_hafs_alignedwithTafseer.json` — source de vérité dans le dépôt `geberlms` :
  `geberlms/input/forcastedcourses/qurandb/tafseerinput/quran_hafs_alignedwithTafseer.json`.
  **Pas de conversion vers Warsh** (décision annulée).

### Méthode d'extraction automatique (`_insert_tafseer.py`)
- **Squelette de consonnes** : retire diacritiques, alef (toutes formes
  `أإآاٱٰ`), hamza, tatweel `ـ` → tolérant aux écarts d'OCR
  (alef suscrit `ٰ`, `تَزِرُ`/`نَزِرُ`…).
- **Alignement verset ↔ bloc par programmation dynamique** (ordre + couverture
  complète), puis regroupement en segments de verset consécutifs pour couper le
  tafseer au bon endroit (le fragment cité, pas le verset entier).
- **Idempotent** : ré-exécutable sans doublon (à lancer sur un fichier propre :
  `git checkout 1de1b6f -- bahjat-al-nazar.html` si besoin).

### Stratégie actuelle (manuelle)
À partir de maintenant, **l'utilisateur fournit lui-même le texte du tafseer**
pour chaque question, et on l'insère avec les balises ci-dessus (une paire de
balises par verset quand une question en cite plusieurs).

---

## 6. Développement local & Déploiement

### Lancer en local (avec URLs sans `.html`, comme sur Cloudflare Pages)

```bash
python3 -c '
import http.server, os
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = super().translate_path(path)
        if (not os.path.exists(p) or (os.path.isdir(p) and not os.path.exists(os.path.join(p, "index.html")))) and os.path.isfile(p + ".html"):
            return p + ".html"
        return p
http.server.ThreadingHTTPServer(("", 8788), H).serve_forever()
'
```

Puis ouvrir `http://localhost:8788/` (ex. `http://localhost:8788/mushaf#p=1&mode=single`).

### Déploiement

```bash
# envoyer sur GitHub
git push

# déployer sur Cloudflare Pages (depuis la racine du dépôt, compte haroudm)
../geberlms/node_modules/.bin/wrangler pages deploy . --project-name tebbane
```

---

## 7. Travail restant

- ~31 versets de بهجة النظر à traiter **manuellement** (stratégie ci-dessus) :
  - **numéros de verset erronés dans l'OCR du livre** (ex. المائدة 2 cité « 4 »,
    آل عمران 29 cité « 49 », الأنعام 59 cité « 95 », البقرة 24 cité « 42 ») ;
  - **citations multi-versets** (ex. النجم 3-4, القلم 11, الأنعام 76, الأنبياء 63) ;
  - **tafseer absent de la source MTN** (ex. الزخرف 15, إبراهيم 10, الأنبياء 18,
    الحج 7, النساء 164, التوبة 100, النجم 27).

---

## 8. Pages non liées au site (validation en cours)

Pages **déployées** sur `tebbane.pages.dev` mais **non liées** depuis l'accueil,
les catégories ni la barre de défilement — accessibles uniquement par URL directe.

| Lien direct | Contenu |
|---|---|
| <https://tebbane.pages.dev/uns-al-majalis/> | **أنس المجالس** — 74 leçons (المقدمة + الدروس + الفوائد والمسائل, الجزءان). En attente de validation. |
| <https://tebbane.pages.dev/aqwal-al-malikiyya/> | **أقوال السادة المالكية في تنزيه رب البرية عن الجهة والمكان والجسمية** — 68 leçons. Retiré de « العقيدة » en attendant révision. |

> À maintenir à jour : quand une page est intégrée à une catégorie, la retirer
> de cette liste ; quand une nouvelle page est générée « non liée », l'ajouter.
