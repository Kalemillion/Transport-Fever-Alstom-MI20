# MI20 — mod Transport Fever

*Français · [English](README.en.md)*

Dossier de travail du mod **MI20** (RER B) : sources du mod (Transport Fever 3, avec
export Transport Fever 2), outils de mesure hors jeu, textes des versions publiées,
documentation et références visuelles.

## Organisation

| Dossier | Contenu |
|---|---|
| `documentation/` | Documentation du projet : `dossier_technique.md`, `conception_soufflets.md`, `audit_bonnes_pratiques.md`. Chaque document a sa version anglaise à côté (`*.en.md`). `archive/` : documents abandonnés et traces historiques (`plan_audio_abandonne.md`, `renommage_images.csv`). |
| `outils/mod/` | Sources du mod : génération de la géométrie, des textures, des animations, des modèles, des textes de boutique et des icônes ; scripts Lua embarqués. |
| `outils/` | Outils d'analyse hors jeu, en trois familles : `photo/` (calage de caméra, superposition du modèle sur une photo, redressement), `reconstruction/` (photogrammétrie de la vidéo, COLMAP + OpenMVS), `sim/` (banc de mesure des soufflets ; sorties dans `sim/resultats/`). |
| `modele_3d/` | Le modèle 3D exporté pour d'autres logiciels : glTF 2.0 par voiture et par rame, fichier Blender, textures PNG. Voir `modele_3d/LISEZMOI.md`. |
| `publication/` | Contenu des versions en ligne, tel que publié : `tpf3/` (mod.io 6591319 : `mod.json`, `strings.json`) et `tpf2/` (mod.io 6592269 : `mod.lua`, `strings.lua`, `modio_fileid.txt`) — les textes des paquets en ligne, sans les paquets eux-mêmes — plus `modio/` (logo, galerie) et `icones_boutique/`. |
| `references/` | Matériel de référence : `logos/` (SVG), `photos/` (par zone du train), `planches/` (montages, comparaisons photo/rendu), `videos/`. |

## Points d'entrée

- `outils/mod/build.py <dossier mod> <dossier textures> [dossier TF2]` : construit le dossier du mod
  (variante TF2 incluse si le 3e argument est donné).
- `outils/mod/export_3d.py <dossier mod> <dossier textures> <dossier sortie>` : modèle 3D en glTF
  et en fichier Blender (`modele_3d/`), à partir du mod construit.
- `outils/mod/textures.py <dossier sortie>` : atlas DDS et textures. `outils/mod/render.py` : scènes Blender.
- `outils/mod/build_icons.py <dossier mod> <dossier rendus>` : icônes du jeu à partir des rendus.
- `outils/mod/check_mod.py <dossier mod>`, `outils/mod/check_tf2.py <dossier TF2>` : contrôle des références.
- `outils/mod/girouette/` : sources de la girouette (polices, textes, scripts Lua) ;
  `outils/mod/girouette/build_codes.py` régénère la table de compression des noms de gares.
- `references/photos/bogies/moteur_ref/schema_bogie.py` : redessine `schema_conception.png`.

Les outils de `outils/photo/` s'exécutent depuis leur propre dossier (ils importent leurs
voisins par `sys.path.insert(0, '.')`).

## Conventions de nommage

1. **Minuscules, sans accent ni espace** : `snake_case` ASCII pour les dossiers, les scripts,
   les documents et les images de référence.
2. **Exceptions : noms imposés par le jeu** — `*@2x.tga`, `*_cblend@2x.tga`,
   `mod.script.lua`, `mi20_girouette.*.lua`, `mi20_afficheur.script.lua`, `icons_jeu/*.tga`,
   `mi20_plaque_<n>.ttf`, `doto.ttf` — ainsi que les fichiers recopiés tels quels des
   paquets en ligne (`publication/tpf2/*`).
3. **Un dossier = un rôle** ; un sous-dossier de plus quand un rôle couvre plusieurs familles
   (`outils/photo`, `outils/reconstruction`, `outils/sim`, `documentation/archive`).
4. **Le nom dit le rôle** : `build.py` (construction), `specs.py` (dimensions et constantes
   partagées), `textures.py` (atlas), `check_mod.py` (contrôle), `export_tf2.py` (export TF2),
   `shop_texts.py` (textes de boutique), `build_icons.py` (icônes). Les noms courts déjà
   employés comme identifiants dans tout le code (`geo`, `face`, `render`) sont conservés.
5. **Images de référence** : nom descriptif en français, slug ASCII ; le numéro de la photo
   d'origine est conservé quand il existe (`..._alstom_samuel_dhote_1710400.webp`). Les
   captures d'écran sont nommées d'après leur contenu.
6. **Sorties et fichiers temporaires** : `outils/sim/resultats/` ; `_j.lua` et `_b.lua`
   (écrits par les contrôles) sont ignorés par git.
7. **Documentation en deux langues** : français dans `<nom>.md`, anglais dans `<nom>.en.md`
   (`README.md` / `README.en.md` à la racine ; `LISEZMOI.md` / `README.md` dans `modele_3d/`).

## Divers

- `.gitattributes` : `* -text` (aucune conversion des fins de ligne).
- Les références visuelles sont en WebP (qualité 80), issues des PNG et JPEG d'origine.
